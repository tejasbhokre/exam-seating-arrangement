from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.db import transaction

from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAdminUser
from .models import Room, Seat

from .seating_logic import choose_seats

from .models import (
    Student,
    Exam,
    Room,
    Seat,
    SeatingAllocation,
    Invigilator,
    StudentExam,
    StudentUser,
)

from .serializers import (
    StudentSerializer,
    ExamSerializer,
    RoomSerializer,
    SeatSerializer,
    SeatingAllocationSerializer,
    InvigilatorSerializer,
)


@login_required(login_url='/login/')
def dashboard(request):
    return render(request, 'index.html')


def student_login(request):
    error = ''

    if request.method == 'POST':
        roll_no = request.POST.get('roll_no', '').strip()
        password = request.POST.get('password', '')

        try:
            student_profile = StudentUser.objects.select_related(
                'student', 'user'
            ).get(student__roll_no=roll_no)
        except StudentUser.DoesNotExist:
            student_profile = None

        if student_profile is not None:
            user = authenticate(
                request,
                username=student_profile.user.username,
                password=password,
            )

            if user is not None:
                login(request, user)
                return redirect('student_dashboard')

        error = 'Invalid roll number or password.'

    return render(
        request,
        'student_login.html',
        {'error': error},
    )



class StudentListView(generics.ListCreateAPIView):
    permission_classes = [IsAdminUser]
    queryset = Student.objects.all()
    serializer_class = StudentSerializer


class ExamListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = Exam.objects.all()
    serializer_class = ExamSerializer


class RoomListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = Room.objects.all()
    serializer_class = RoomSerializer


class SeatListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = Seat.objects.all()
    serializer_class = SeatSerializer


class SeatingAllocationListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = SeatingAllocation.objects.all()
    serializer_class = SeatingAllocationSerializer


class InvigilatorListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = Invigilator.objects.all()
    serializer_class = InvigilatorSerializer




class StudentExamListView(generics.ListAPIView):
    permission_classes = [IsAdminUser]
    queryset = StudentExam.objects.all()
    serializer_class = None

    def list(self, request, *args, **kwargs):
        registrations = self.get_queryset()

        data = [
            {
                "student_id": registration.student_id,
                "exam_id": registration.exam_id,
            }
            for registration in registrations
        ]

        return Response(data)

    def post(self, request, *args, **kwargs):
        student_id = request.data.get('student_id')
        exam_id = request.data.get('exam_id')

        if not student_id or not exam_id:
            return Response(
                {"error": "student_id and exam_id are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            student = Student.objects.get(pk=student_id)
            exam = Exam.objects.get(pk=exam_id)
        except (Student.DoesNotExist, Exam.DoesNotExist):
            return Response(
                {"error": "Student or examination not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        registration, created = StudentExam.objects.get_or_create(
            student=student,
            exam=exam,
        )

        return Response(
            {
                "message": (
                    "Registration created."
                    if created
                    else "Student is already registered for this exam."
                ),
                "student_id": registration.student_id,
                "exam_id": registration.exam_id,
            },
            status=status.HTTP_201_CREATED if created else status.HTTP_200_OK,
        )


def ensure_room_seats_exist():
    """
    Create any missing seat records up to each room's capacity.
    Existing seats and seating allocations are preserved.
    """
    for room in Room.objects.all().order_by('room_no'):
        existing_seat_numbers = set(
            Seat.objects.filter(room_id=room.room_id)
            .values_list('seat_no', flat=True)
        )

        missing_seats = [
            Seat(room_id=room.room_id, seat_no=seat_no)
            for seat_no in range(1, room.capacity + 1)
            if seat_no not in existing_seat_numbers
        ]

        if missing_seats:
            Seat.objects.bulk_create(missing_seats)


class AddStudentAndRegisterView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        student_data = {
            'roll_no': request.data.get('roll_no'),
            'student_name': request.data.get('student_name'),
            'email': request.data.get('email') or None,
            'phone': request.data.get('phone') or None,
            'department': request.data.get('department'),
            'batch': request.data.get('batch'),
        }
        exam_id = request.data.get('exam_id')

        with transaction.atomic():
            student_serializer = StudentSerializer(data=student_data)

            if not student_serializer.is_valid():
                return Response(
                    student_serializer.errors,
                    status=status.HTTP_400_BAD_REQUEST,
                )

            try:
                exam = Exam.objects.get(pk=exam_id)
            except (Exam.DoesNotExist, TypeError, ValueError):
                return Response(
                    {'error': 'Please select a valid examination.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

            student = student_serializer.save()

            registration, created = StudentExam.objects.get_or_create(
                student=student,
                exam=exam,
            )

            if not created:
                return Response(
                    {'error': 'The student is already registered for this exam.'},
                    status=status.HTTP_400_BAD_REQUEST,
                )

        return Response(
            {
                'message': 'Student created and registered successfully.',
                'student_id': student.student_id,
                'roll_no': student.roll_no,
                'exam_id': exam.exam_id,
            },
            status=status.HTTP_201_CREATED,
        )



class EditStudentView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        student_id = request.data.get('student_id')

        if not student_id:
            return Response(
                {'error': 'Please provide student_id.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            student = Student.objects.get(pk=student_id)
        except (Student.DoesNotExist, TypeError, ValueError):
            return Response(
                {'error': 'Student not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        student_data = {
            'roll_no': request.data.get('roll_no'),
            'student_name': request.data.get('student_name'),
            'email': request.data.get('email') or None,
            'phone': request.data.get('phone') or None,
            'department': request.data.get('department'),
            'batch': request.data.get('batch'),
        }

        serializer = StudentSerializer(
            student,
            data=student_data,
            partial=True,
        )

        if not serializer.is_valid():
            return Response(
                serializer.errors,
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()

        return Response(
            {
                'message': 'Student updated successfully.',
                'student_id': student.student_id,
                'roll_no': student.roll_no,
                'student_name': student.student_name,
            },
            status=status.HTTP_200_OK,
        )


class DeleteStudentView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        student_id = request.data.get('student_id')

        if not student_id:
            return Response(
                {'error': 'Please provide student_id.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            student = Student.objects.get(pk=student_id)
        except (Student.DoesNotExist, TypeError, ValueError):
            return Response(
                {'error': 'Student not found.'},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Protect linked student login accounts.
        if StudentUser.objects.filter(student_id=student_id).exists():
            return Response(
                {
                    'error': (
                        'This student has a login account. '
                        'Deletion is blocked to protect the account.'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            with transaction.atomic():
                # Delete this student's seating allocations first.
                SeatingAllocation.objects.filter(
                    student_id=student_id
                ).delete()

                # Delete this student's exam registrations.
                StudentExam.objects.filter(
                    student_id=student_id
                ).delete()

                # Finally, delete the student record.
                student.delete()

        except Exception:
            return Response(
                {
                    'error': (
                        'Student could not be deleted. '
                        'Check whether other records depend on this student.'
                    )
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        return Response(
            {
                'message': (
                    'Student, seating allocations, and registrations '
                    'deleted successfully.'
                ),
                'student_id': student_id,
            },
            status=status.HTTP_200_OK,
        )


class AutomaticSeatingView(APIView):
    permission_classes = [IsAdminUser]

    def post(self, request):
        exam_id = request.data.get('exam_id')

        if exam_id is None or exam_id == '':
            return Response(
                {'error': 'Please provide exam_id.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            exam_id = int(exam_id)
        except (TypeError, ValueError):
            return Response(
                {'error': 'exam_id must be a valid integer.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if exam_id <= 0:
            return Response(
                {'error': 'exam_id must be a positive integer.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        with transaction.atomic():
            ensure_room_seats_exist()

            
            # Lock this exam row while processing its allocations.
            exam = (
                Exam.objects.select_for_update()
                .filter(exam_id=exam_id)
                .first()
            )

            if exam is None:
                return Response(
                    {'error': 'Exam not found.'},
                    status=status.HTTP_404_NOT_FOUND,
                )

            registrations = (
                StudentExam.objects.filter(exam_id=exam_id)
                .order_by('student_id')
            )

            already_allocated_ids = set(
                SeatingAllocation.objects.filter(
                    exam_id=exam_id
                ).values_list('student_id', flat=True)
            )

            pending_student_ids = [
                registration.student_id
                for registration in registrations
                if registration.student_id not in already_allocated_ids
            ]

            occupied_seat_ids = set(
                SeatingAllocation.objects.filter(
                    exam_id=exam_id
                ).values_list('seat_id', flat=True)
            )

            available_seats = list(
                Seat.objects.exclude(
                    seat_id__in=occupied_seat_ids
                )
                .select_related('room')
                .order_by('room__room_no', 'seat_no')
            )

            seat_options = [
                {
                    'seat_id': seat.seat_id,
                    'room_no': seat.room.room_no,
                    'seat_no': seat.seat_no,
                }
                for seat in available_seats
            ]

            selected_allocations = choose_seats(
                pending_student_ids,
                seat_options,
            )

            allocations = [
                SeatingAllocation(
                    student_id=item['student_id'],
                    exam_id=exam_id,
                    seat_id=item['seat_id'],
                    allocation_status='Allocated',
                )
                for item in selected_allocations
            ]

            if allocations:
                SeatingAllocation.objects.bulk_create(allocations)

        return Response(
            {
                'message': 'Automatic seating completed.',
                'exam_id': exam_id,
                'new_allocations': len(allocations),
                'students_without_seats': max(
                    0,
                    len(pending_student_ids) - len(allocations),
                ),
                'allocations': [
                    {
                        'student_id': allocation.student_id,
                        'seat_id': allocation.seat_id,
                    }
                    for allocation in allocations
                ],
            },
            status=status.HTTP_200_OK,
        )

@login_required(login_url='/student-login/')
def student_dashboard(request):
    try:
        student_profile = request.user.student_profile
    except StudentUser.DoesNotExist:
        return redirect('student_login')

    allocations = SeatingAllocation.objects.filter(
        student=student_profile.student
    ).select_related('exam', 'seat')

    return render(
        request,
        'student_dashboard.html',
        {'allocations': allocations},
    )

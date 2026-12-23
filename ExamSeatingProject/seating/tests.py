from django.test import SimpleTestCase, TransactionTestCase
from django.db import connection
from rest_framework.test import APIRequestFactory

from seating.views import AutomaticSeatingView
from seating.seating_logic import choose_seats

from seating.models import (
    Department,
    Batch,
    Subject,
    Student,
    Exam,
    Room,
    Seat,
    StudentExam,
    SeatingAllocation,
)

class AutomaticSeatingValidationTests(SimpleTestCase):
    def setUp(self):
        self.factory = APIRequestFactory()

    def test_missing_exam_id_returns_400(self):
        request = self.factory.post(
            '/api/automatic-seating/',
            {},
            format='json',
        )

        response = AutomaticSeatingView.as_view()(request)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data['error'],
            'Please provide exam_id.',
        )

    def test_invalid_exam_id_returns_400(self):
        request = self.factory.post(
            '/api/automatic-seating/',
            {'exam_id': 'not-a-number'},
            format='json',
        )

        response = AutomaticSeatingView.as_view()(request)

        self.assertEqual(response.status_code, 400)
        self.assertEqual(
            response.data['error'],
            'exam_id must be a valid integer.',
        )

class ChooseSeatsTests(SimpleTestCase):
    def test_assigns_next_available_seat(self):
        students = [11]
        seats = [
            {
                'seat_id': 6,
                'room_no': '102',
                'seat_no': 1,
            },
            {
                'seat_id': 7,
                'room_no': '102',
                'seat_no': 2,
            },
        ]

        result = choose_seats(students, seats)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['student_id'], 11)
        self.assertEqual(result[0]['seat_id'], 6)
        self.assertEqual(result[0]['room_no'], '102')

    def test_returns_no_allocations_when_no_students_pending(self):
        result = choose_seats([], [
            {
                'seat_id': 6,
                'room_no': '102',
                'seat_no': 1,
            },
        ])

        self.assertEqual(result, [])

    def test_does_not_allocate_more_students_than_seats(self):
        students = [11, 12]
        seats = [
            {
                'seat_id': 6,
                'room_no': '102',
                'seat_no': 1,
            },
        ]

        result = choose_seats(students, seats)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['student_id'], 11)
    
    def test_assigns_pending_student_to_next_available_seat(self):
        pending_student_ids = [11]

        available_seats = [
            {
                'seat_id': 6,
                'room_no': '102',
                'seat_no': 1,
            },
            {
                'seat_id': 7,
                'room_no': '102',
                'seat_no': 2,
            },
        ]

        result = choose_seats(
            pending_student_ids,
            available_seats,
        )

        self.assertEqual(
            result,
            [
                {
                    'student_id': 11,
                    'seat_id': 6,
                    'room_no': '102',
                    'seat_no': 1,
                }
            ],
        )
    
    def test_skips_duplicate_student_ids(self):
        students = [11, 11]
        seats = [
            {
                'seat_id': 6,
                'room_no': '102',
                'seat_no': 1,
            },
            {
                'seat_id': 7,
                'room_no': '102',
                'seat_no': 2,
            },
        ]

        result = choose_seats(students, seats)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['student_id'], 11)

    def test_skips_duplicate_seat_ids(self):
        students = [11, 12]
        seats = [
            {
                'seat_id': 6,
                'room_no': '102',
                'seat_no': 1,
            },
            {
                'seat_id': 6,
                'room_no': '102',
                'seat_no': 1,
            },
        ]

        result = choose_seats(students, seats)

        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['seat_id'], 6)
        self.assertEqual(result[0]['student_id'], 11)
    
    def test_duplicate_student_does_not_skip_next_student(self):
        students = [11, 11, 12]

        seats = [
            {
                "seat_id": 6,
                "room_no": "102",
                "seat_no": 1,
            },
            {
                "seat_id": 7,
                "room_no": "102",
                "seat_no": 2,
            },
            {
                "seat_id": 8,
                "room_no": "102",
                "seat_no": 3,
            },
        ]

        result = choose_seats(students, seats)

        self.assertEqual(
            [item["student_id"] for item in result],
            [11, 12],
        )

        self.assertEqual(
            [item["seat_id"] for item in result],
            [6, 7],
        )


class TestDatabaseSafetyTests(SimpleTestCase):
    def test_database_configuration_points_to_test_database(self):
        self.assertEqual(
            connection.settings_dict['TEST']['NAME'],
            'exam_seating_test',
        )

class AutomaticSeatingDatabaseTests(TransactionTestCase):
    databases = {'default'}

    test_models = [
        Department,
        Batch,
        Subject,
        Student,
        Exam,
        Room,
        Seat,
        StudentExam,
        SeatingAllocation,
    ]

    created_models = []

    @classmethod
    def setUpClass(cls):
        super().setUpClass()

        active_name = connection.settings_dict['NAME']
        test_name = connection.settings_dict.get('TEST', {}).get('NAME')

        # Refuse to create tables unless Django selected the test database.
        if (
            active_name != 'exam_seating_test'
            or test_name != 'exam_seating_test'
            or active_name == 'exam_seating_arrangement'
        ):
            super().tearDownClass()
            raise RuntimeError(
                'Safety check failed. Refusing to create tables. '
                f'Active database: {active_name!r}; '
                f'configured test database: {test_name!r}.'
            )

        cls.created_models = []

        try:
            with connection.schema_editor() as schema_editor:
                for model in cls.test_models:
                    schema_editor.create_model(model)
                    cls.created_models.append(model)
        except Exception:
            # If setup fails partway through, remove only tables
            # created by this setup, in reverse dependency order.
            try:
                with connection.schema_editor() as schema_editor:
                    for model in reversed(cls.created_models):
                        schema_editor.delete_model(model)
            finally:
                cls.created_models = []
                super().tearDownClass()
            raise

    @classmethod
    def tearDownClass(cls):
        try:
            active_name = connection.settings_dict['NAME']
            test_name = connection.settings_dict.get('TEST', {}).get('NAME')

            if (
                active_name != 'exam_seating_test'
                or test_name != 'exam_seating_test'
            ):
                raise RuntimeError(
                    'Safety check failed. Refusing to drop tables. '
                    f'Active database: {active_name!r}; '
                    f'configured test database: {test_name!r}.'
                )

            with connection.schema_editor() as schema_editor:
                for model in reversed(cls.created_models):
                    schema_editor.delete_model(model)

            cls.created_models = []
        finally:
            super().tearDownClass()

    def test_pending_student_receives_and_saves_a_seat(self):
        department = Department.objects.create(
            department_name='Test Department'
        )

        batch = Batch.objects.create(
            batch_name='Test Batch',
            start_year='2026',
            end_year='2030',
            department=department,
        )

        subject = Subject.objects.create(
            subject_code='TESTDBMS',
            subject_name='Test DBMS',
        )

        exam = Exam.objects.create(
            subject=subject,
            exam_name='Test Seating Exam',
            exam_date='2026-11-01',
            start_time='09:00:00',
            end_time='12:00:00',
        )

        student = Student.objects.create(
            roll_no='TEST001',
            student_name='Test Student',
            email='test@example.com',
            phone='9000000000',
            department=department,
            batch=batch,
        )

        room = Room.objects.create(
            room_no='TEST101',
            building='Test Block',
            floor=1,
            capacity=2,
        )

        seat = Seat.objects.create(
            room=room,
            seat_no=1,
        )

        StudentExam.objects.create(
            student=student,
            exam=exam,
        )

        request = APIRequestFactory().post(
            '/api/automatic-seating/',
            {'exam_id': exam.exam_id},
            format='json',
        )

        response = AutomaticSeatingView.as_view()(request)

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data['new_allocations'], 1)
        self.assertEqual(response.data['students_without_seats'], 0)

        allocation = SeatingAllocation.objects.get(
            exam_id=exam.exam_id,
            student_id=student.student_id,
        )

        self.assertEqual(allocation.seat_id, seat.seat_id)
        self.assertEqual(allocation.allocation_status, 'Allocated')

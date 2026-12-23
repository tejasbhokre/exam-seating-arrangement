
from django.urls import path
from .views import (
    StudentListView,
    ExamListView,
    DeleteStudentView,
    RoomListView,
    SeatListView,
    SeatingAllocationListView,
    InvigilatorListView,
    StudentExamListView,
    AddStudentAndRegisterView,
    EditStudentView,
    AutomaticSeatingView,
    dashboard,
)

urlpatterns = [
    path('', dashboard, name='dashboard'),
    path('students/', StudentListView.as_view(), name='student-list'),
    path(
    'add-student-and-register/',
    AddStudentAndRegisterView.as_view(),
    name='add-student-and-register',
),
    path(
        'edit-student/',
        EditStudentView.as_view(),
        name='edit-student',
    ),
    path('delete-student/', DeleteStudentView.as_view(), name='delete_student'),
    path('exams/', ExamListView.as_view(), name='exam-list'),
    path('rooms/', RoomListView.as_view(), name='room-list'),
    path('seats/', SeatListView.as_view(), name='seat-list'),
    path('allocations/', SeatingAllocationListView.as_view(), name='allocation-list'),
    path('invigilators/', InvigilatorListView.as_view(), name='invigilator-list'),
    path('student-exams/', StudentExamListView.as_view(), name='student-exam-list'),
    path(
    'automatic-seating/',
    AutomaticSeatingView.as_view(),
    name='automatic-seating'
),
]

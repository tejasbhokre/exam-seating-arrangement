
# This is an auto-generated Django model module.
# Existing database tables are unmanaged by Django.

from django.db import models


class Batch(models.Model):
    batch_id = models.AutoField(db_column='Batch_ID', primary_key=True)
    batch_name = models.CharField(db_column='Batch_Name', max_length=50)
    start_year = models.TextField(db_column='Start_Year', blank=True, null=True)
    end_year = models.TextField(db_column='End_Year', blank=True, null=True)
    department = models.ForeignKey(
        'Department',
        models.DO_NOTHING,
        db_column='Department_ID',
    )

    class Meta:
        managed = False
        db_table = 'batch'

    def __str__(self):
        return self.batch_name


class Department(models.Model):
    department_id = models.AutoField(db_column='Department_ID', primary_key=True)
    department_name = models.CharField(
        db_column='Department_Name',
        unique=True,
        max_length=100,
    )

    class Meta:
        managed = False
        db_table = 'department'

    def __str__(self):
        return self.department_name


class Exam(models.Model):
    exam_id = models.AutoField(db_column='Exam_ID', primary_key=True)
    subject = models.ForeignKey(
        'Subject',
        models.DO_NOTHING,
        db_column='Subject_ID',
    )
    exam_name = models.CharField(db_column='Exam_Name', max_length=100)
    exam_date = models.DateField(db_column='Exam_Date')
    start_time = models.TimeField(db_column='Start_Time')
    end_time = models.TimeField(db_column='End_Time')

    class Meta:
        managed = False
        db_table = 'exam'

    def __str__(self):
        return self.exam_name


class Invigilator(models.Model):
    invigilator_id = models.AutoField(
        db_column='Invigilator_ID',
        primary_key=True,
    )
    invigilator_name = models.CharField(
        db_column='Invigilator_Name',
        max_length=100,
    )
    phone = models.CharField(
        db_column='Phone',
        max_length=15,
        blank=True,
        null=True,
    )
    email = models.CharField(
        db_column='Email',
        max_length=100,
        blank=True,
        null=True,
    )

    class Meta:
        managed = False
        db_table = 'invigilator'

    def __str__(self):
        return self.invigilator_name


class Room(models.Model):
    room_id = models.AutoField(db_column='Room_ID', primary_key=True)
    room_no = models.CharField(
        db_column='Room_No',
        unique=True,
        max_length=20,
    )
    building = models.CharField(
        db_column='Building',
        max_length=100,
        blank=True,
        null=True,
    )
    floor = models.IntegerField(
        db_column='Floor',
        blank=True,
        null=True,
    )
    capacity = models.IntegerField(db_column='Capacity')

    class Meta:
        managed = False
        db_table = 'room'

    def __str__(self):
        return self.room_no


class RoomInvigilator(models.Model):
    assignment_id = models.AutoField(
        db_column='Assignment_ID',
        primary_key=True,
    )
    room = models.ForeignKey(
        Room,
        models.DO_NOTHING,
        db_column='Room_ID',
    )
    invigilator = models.ForeignKey(
        Invigilator,
        models.DO_NOTHING,
        db_column='Invigilator_ID',
    )
    exam = models.ForeignKey(
        Exam,
        models.DO_NOTHING,
        db_column='Exam_ID',
    )
    assignment_date = models.DateField(db_column='Assignment_Date')

    class Meta:
        managed = False
        db_table = 'room_invigilator'

    def __str__(self):
        return f"{self.invigilator} - {self.room} - {self.exam}"


class Seat(models.Model):
    seat_id = models.AutoField(db_column='Seat_ID', primary_key=True)
    room = models.ForeignKey(
        Room,
        models.DO_NOTHING,
        db_column='Room_ID',
    )
    seat_no = models.IntegerField(db_column='Seat_No')

    class Meta:
        managed = False
        db_table = 'seat'
        unique_together = (('room', 'seat_no'),)

    def __str__(self):
        return f"{self.room} - Seat {self.seat_no}"


class SeatingAllocation(models.Model):
    allocation_id = models.AutoField(
        db_column='Allocation_ID',
        primary_key=True,
    )
    student = models.ForeignKey(
        'Student',
        models.DO_NOTHING,
        db_column='Student_ID',
    )
    exam = models.ForeignKey(
        Exam,
        models.DO_NOTHING,
        db_column='Exam_ID',
    )
    seat = models.ForeignKey(
        Seat,
        models.DO_NOTHING,
        db_column='Seat_ID',
    )
    allocation_status = models.CharField(
        db_column='Allocation_Status',
        max_length=20,
        blank=True,
        null=True,
    )
    allocated_at = models.DateTimeField(
        db_column='Allocated_At',
        blank=True,
        null=True,
    )

    class Meta:
        managed = False
        db_table = 'seating_allocation'
        unique_together = (('exam', 'seat'),)

    def __str__(self):
        return f"{self.student} - {self.exam} - {self.seat}"


class Student(models.Model):
    student_id = models.AutoField(db_column='Student_ID', primary_key=True)
    roll_no = models.CharField(
        db_column='Roll_No',
        unique=True,
        max_length=30,
    )
    student_name = models.CharField(
        db_column='Student_Name',
        max_length=100,
    )
    email = models.CharField(
        db_column='Email',
        max_length=100,
        blank=True,
        null=True,
    )
    phone = models.CharField(
        db_column='Phone',
        max_length=15,
        blank=True,
        null=True,
    )
    department = models.ForeignKey(
        Department,
        models.DO_NOTHING,
        db_column='Department_ID',
    )
    batch = models.ForeignKey(
        Batch,
        models.DO_NOTHING,
        db_column='Batch_ID',
    )

    class Meta:
        managed = False
        db_table = 'student'

    def __str__(self):
        return f"{self.student_name} ({self.roll_no})"


class StudentExam(models.Model):
    pk = models.CompositePrimaryKey('student', 'exam')
    student = models.ForeignKey(
        'Student',
        models.DO_NOTHING,
        db_column='Student_ID',
    )
    exam = models.ForeignKey(
        'Exam',
        models.DO_NOTHING,
        db_column='Exam_ID',
    )

    class Meta:
        managed = False
        db_table = 'student_exam'

    def __str__(self):
        return f"{self.student} - {self.exam}"


class Subject(models.Model):
    subject_id = models.AutoField(db_column='Subject_ID', primary_key=True)
    subject_code = models.CharField(
        db_column='Subject_Code',
        unique=True,
        max_length=20,
    )
    subject_name = models.CharField(
        db_column='Subject_Name',
        max_length=100,
    )

    class Meta:
        managed = False
        db_table = 'subject'

    def __str__(self):
        return f"{self.subject_code} - {self.subject_name}"


from django.conf import settings


class StudentUser(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='student_profile',
    )
    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        db_column='Student_ID',
        related_name='user_profile',
    )

    class Meta:
        db_table = 'student_user'

    def __str__(self):
        return f"{self.student.roll_no} account"

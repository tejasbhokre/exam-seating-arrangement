from rest_framework import serializers
from .models import Student, Exam


class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = '__all__'


class ExamSerializer(serializers.ModelSerializer):
    class Meta:
        model = Exam
        fields = '__all__'

from .models import Room, Seat, SeatingAllocation, Invigilator


class RoomSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = '__all__'


class SeatSerializer(serializers.ModelSerializer):
    class Meta:
        model = Seat
        fields = '__all__'


class SeatingAllocationSerializer(serializers.ModelSerializer):
    class Meta:
        model = SeatingAllocation
        fields = '__all__'


class InvigilatorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invigilator
        fields = '__all__'

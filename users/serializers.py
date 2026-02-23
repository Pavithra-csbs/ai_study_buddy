from rest_framework import serializers
from .models import Student, Subject

class StudentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'semester', 'total_points', 'streak_days', 'dark_mode']
        read_only_fields = ['total_points', 'streak_days']

class SubjectSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subject
        fields = ['id', 'student', 'name', 'exam_date', 'priority', 'difficulty', 'color', 'created_at']
        read_only_fields = ['student']

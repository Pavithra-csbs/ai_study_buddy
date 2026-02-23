from rest_framework import serializers
from .models import Timetable, StudySession, Topic, ProgressReport, PomodoroSession

class TopicSerializer(serializers.ModelSerializer):
    class Meta:
        model = Topic
        fields = '__all__'

class StudySessionSerializer(serializers.ModelSerializer):
    subject_name = serializers.ReadOnlyField(source='subject.name')
    
    class Meta:
        model = StudySession
        fields = '__all__'

class TimetableSerializer(serializers.ModelSerializer):
    sessions = StudySessionSerializer(many=True, read_only=True)
    
    class Meta:
        model = Timetable
        fields = '__all__'

class ProgressReportSerializer(serializers.ModelSerializer):
    completion_percentage = serializers.ReadOnlyField()
    
    class Meta:
        model = ProgressReport
        fields = '__all__'

class PomodoroSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = PomodoroSession
        fields = '__all__'

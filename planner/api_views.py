from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Timetable, StudySession, Topic, ProgressReport
from .serializers import TimetableSerializer, StudySessionSerializer, TopicSerializer, ProgressReportSerializer
from .ai_service import generate_timetable_ai

class TimetableViewSet(viewsets.ModelViewSet):
    serializer_class = TimetableSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Timetable.objects.filter(student=self.request.user)

    @action(detail=False, methods=['post'])
    def generate(self, request):
        subjects = request.user.subjects.all()
        if not subjects:
            return Response({"error": "No subjects added"}, status=status.HTTP_400_BAD_REQUEST)
        
        Timetable.objects.filter(student=request.user, is_active=True).update(is_active=False)
        sessions_data = generate_timetable_ai(request.user, subjects)
        
        # Simple implementation for API
        from datetime import date, datetime
        dates = [datetime.strptime(s['day'], '%Y-%m-%d').date() for s in sessions_data]
        timetable = Timetable.objects.create(
            student=request.user,
            title=f'AI Plan {date.today()}',
            start_date=min(dates),
            end_date=max(dates),
        )
        
        for s in sessions_data:
            StudySession.objects.create(
                timetable=timetable,
                subject=subjects.filter(name__iexact=s['subject']).first() or subjects.first(),
                date=datetime.strptime(s['day'], '%Y-%m-%d').date(),
                duration_hours=s.get('duration_hours', 1.5),
                notes=s.get('topic', '')
            )
        
        return Response(TimetableSerializer(timetable).data)

class StudySessionViewSet(viewsets.ModelViewSet):
    serializer_class = StudySessionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return StudySession.objects.filter(timetable__student=self.request.user)

    @action(detail=True, methods=['post'])
    def toggle_complete(self, request, pk=None):
        session = self.get_object()
        session.is_completed = not session.is_completed
        session.save()
        return Response({'status': 'ok', 'is_completed': session.is_completed})

class TopicViewSet(viewsets.ModelViewSet):
    serializer_class = TopicSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Topic.objects.filter(subject__student=self.request.user)

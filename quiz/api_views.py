from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from .models import Quiz, QuizAttempt
from .serializers import QuizSerializer, QuizAttemptSerializer
from planner.ai_service import generate_quiz_ai

class QuizViewSet(viewsets.ModelViewSet):
    serializer_class = QuizSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Quiz.objects.filter(student=self.request.user)

    @action(detail=False, methods=['post'])
    def generate(self, request):
        topic = request.data.get('topic')
        subject_name = request.data.get('subject_name', topic)
        num_q = int(request.data.get('num_questions', 5))
        difficulty = request.data.get('difficulty', 'medium')
        
        questions_data = generate_quiz_ai(subject_name, topic, num_q, difficulty)
        quiz = Quiz.objects.create(
            student=request.user,
            subject_name=subject_name,
            topic=topic,
            difficulty=difficulty,
            num_questions=len(questions_data)
        )
        # (Simplified Question creation logic omitted for brevity, but would be similar to template view)
        return Response(QuizSerializer(quiz).data)

class QuizAttemptViewSet(viewsets.ModelViewSet):
    serializer_class = QuizAttemptSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return QuizAttempt.objects.filter(student=self.request.user)

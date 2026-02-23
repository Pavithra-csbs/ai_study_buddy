from django.urls import path, include
from rest_framework.routers import DefaultRouter
from users.api_views import StudentViewSet, SubjectViewSet
from planner.api_views import TimetableViewSet, StudySessionViewSet, TopicViewSet
from quiz.api_views import QuizViewSet, QuizAttemptViewSet

router = DefaultRouter()
router.register(r'students', StudentViewSet, basename='student-api')
router.register(r'subjects', SubjectViewSet, basename='subject-api')
router.register(r'timetables', TimetableViewSet, basename='timetable-api')
router.register(r'sessions', StudySessionViewSet, basename='session-api')
router.register(r'topics', TopicViewSet, basename='topic-api')
router.register(r'quizzes', QuizViewSet, basename='quiz-api')
router.register(r'attempts', QuizAttemptViewSet, basename='attempt-api')

urlpatterns = [
    path('', include(router.urls)),
]

from django.urls import path
from . import views

app_name = 'quiz'

urlpatterns = [
    path('', views.quiz_home, name='home'),
    path('generate/', views.generate_quiz, name='generate'),
    path('take/<int:quiz_id>/', views.take_quiz, name='take'),
    path('results/<int:attempt_id>/', views.quiz_results, name='results'),
    path('history/', views.quiz_history, name='history'),
]

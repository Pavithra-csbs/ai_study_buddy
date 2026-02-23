from django.urls import path
from . import views

app_name = 'planner'

urlpatterns = [
    path('', views.timetable_home, name='timetable'),
    path('generate/', views.generate_timetable, name='generate'),
    path('session/<int:session_id>/complete/', views.mark_session_complete, name='complete_session'),
    path('progress/', views.progress_view, name='progress'),
    path('topics/<int:subject_id>/', views.topics_view, name='topics'),
    path('topics/toggle/<int:topic_id>/', views.toggle_topic, name='toggle_topic'),
    path('pomodoro/log/', views.log_pomodoro, name='log_pomodoro'),
]

from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('', views.dashboard_home, name='home'),
    path('admin-panel/', views.admin_dashboard, name='admin'),
    path('admin/export/', views.export_student_report, name='export_report'),
    path('leaderboard/', views.leaderboard_view, name='leaderboard'),
]

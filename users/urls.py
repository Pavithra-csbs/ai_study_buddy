from django.urls import path
from . import views

app_name = 'users'

urlpatterns = [
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('subjects/add/', views.add_subject, name='add_subject'),
    path('subjects/delete/<int:pk>/', views.delete_subject, name='delete_subject'),
]

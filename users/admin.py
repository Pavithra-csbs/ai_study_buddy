from django.contrib import admin
from .models import Student, Subject

@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ['username', 'email', 'semester', 'total_points', 'streak_days', 'is_staff']
    list_filter = ['semester', 'is_staff']
    search_fields = ['username', 'email']

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ['name', 'student', 'exam_date', 'priority', 'difficulty']
    list_filter = ['priority']
    search_fields = ['name', 'student__username']

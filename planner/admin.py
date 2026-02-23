from django.contrib import admin
from .models import Timetable, StudySession, Topic, ProgressReport, PomodoroSession


@admin.register(Topic)
class TopicAdmin(admin.ModelAdmin):
    list_display = ['title', 'subject', 'estimated_hours', 'is_completed']
    list_filter = ['is_completed']

@admin.register(Timetable)
class TimetableAdmin(admin.ModelAdmin):
    list_display = ['student', 'title', 'start_date', 'end_date', 'is_active']
    list_filter = ['is_active']

@admin.register(StudySession)
class StudySessionAdmin(admin.ModelAdmin):
    list_display = ['timetable', 'subject', 'date', 'duration_hours', 'is_completed']
    list_filter = ['is_completed', 'day_of_week']

@admin.register(ProgressReport)
class ProgressReportAdmin(admin.ModelAdmin):
    list_display = ['student', 'date', 'sessions_completed', 'sessions_total', 'hours_studied']

@admin.register(PomodoroSession)
class PomodoroAdmin(admin.ModelAdmin):
    list_display = ['student', 'subject', 'started_at', 'duration_minutes', 'is_completed']

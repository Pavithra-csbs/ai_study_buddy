from django.contrib import admin
from .models import Quiz, Question, QuizAttempt, QuestionResponse


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ['topic', 'subject_name', 'student', 'difficulty', 'num_questions', 'created_at']
    list_filter = ['difficulty']
    search_fields = ['topic', 'student__username']

@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ['text', 'quiz', 'correct_option']

@admin.register(QuizAttempt)
class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ['student', 'quiz', 'score', 'total_questions', 'percentage', 'completed_at']
    list_filter = ['completed_at']

@admin.register(QuestionResponse)
class QuestionResponseAdmin(admin.ModelAdmin):
    list_display = ['attempt', 'question', 'selected_option', 'is_correct']

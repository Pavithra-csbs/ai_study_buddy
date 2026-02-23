from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from .models import Quiz, Question, QuizAttempt, QuestionResponse
from users.models import Subject
from planner.ai_service import generate_quiz_ai
import json


@login_required
def quiz_home(request):
    """List all quizzes and history."""
    quizzes = Quiz.objects.filter(student=request.user)
    attempts = QuizAttempt.objects.filter(student=request.user).order_by('-completed_at')[:10]
    subjects = request.user.subjects.all()
    return render(request, 'quiz/quiz_home.html', {
        'quizzes': quizzes,
        'attempts': attempts,
        'subjects': subjects,
    })


@login_required
def generate_quiz(request):
    """Generate a new AI quiz."""
    if request.method == 'POST':
        subject_id = request.POST.get('subject_id')
        topic = request.POST.get('topic', '').strip()
        num_q = int(request.POST.get('num_questions', 5))
        difficulty = request.POST.get('difficulty', 'medium')

        subject = None
        subject_name = topic
        if subject_id:
            subject = Subject.objects.filter(id=subject_id, student=request.user).first()
            if subject:
                subject_name = subject.name

        if not topic:
            messages.error(request, 'Please enter a topic.')
            return redirect('quiz:home')

        questions_data = generate_quiz_ai(subject_name, topic, num_q, difficulty)
        if not questions_data:
            messages.error(request, 'Failed to generate quiz. Try again.')
            return redirect('quiz:home')

        quiz = Quiz.objects.create(
            student=request.user,
            subject=subject,
            subject_name=subject_name,
            topic=topic,
            difficulty=difficulty,
            num_questions=len(questions_data),
        )

        OPTION_MAP = ['A', 'B', 'C', 'D']
        for i, q in enumerate(questions_data):
            opts = q.get('options', ['', '', '', ''])
            while len(opts) < 4:
                opts.append('')
            correct_idx = q.get('correct_index', 0)
            correct_letter = OPTION_MAP[correct_idx] if correct_idx < 4 else 'A'
            Question.objects.create(
                quiz=quiz,
                text=q.get('question', f'Question {i+1}'),
                option_a=opts[0],
                option_b=opts[1],
                option_c=opts[2],
                option_d=opts[3],
                correct_option=correct_letter,
                explanation=q.get('explanation', ''),
                order=i,
            )

        return redirect('quiz:take', quiz_id=quiz.id)

    subjects = request.user.subjects.all()
    return render(request, 'quiz/generate.html', {'subjects': subjects})


@login_required
def take_quiz(request, quiz_id):
    """Take a quiz."""
    quiz = get_object_or_404(Quiz, id=quiz_id, student=request.user)
    questions = quiz.questions.all()

    if request.method == 'POST':
        start_time = int(request.POST.get('start_time', 0))
        elapsed = int(timezone.now().timestamp()) - start_time if start_time else 0

        attempt = QuizAttempt.objects.create(
            quiz=quiz,
            student=request.user,
            total_questions=questions.count(),
            time_taken_seconds=elapsed,
        )

        score = 0
        for question in questions:
            selected = request.POST.get(f'q_{question.id}', '')
            is_correct = selected.upper() == question.correct_option
            if is_correct:
                score += 1
            QuestionResponse.objects.create(
                attempt=attempt,
                question=question,
                selected_option=selected.upper() if selected else 'A',
                is_correct=is_correct,
            )

        attempt.score = score
        attempt.percentage = round((score / questions.count()) * 100, 1) if questions.count() else 0
        attempt.save()

        # Award points based on score
        points = score * 10
        request.user.total_points += points
        request.user.save()

        return redirect('quiz:results', attempt_id=attempt.id)

    return render(request, 'quiz/take_quiz.html', {'quiz': quiz, 'questions': questions})


@login_required
def quiz_results(request, attempt_id):
    """Show quiz results with correct answers."""
    attempt = get_object_or_404(QuizAttempt, id=attempt_id, student=request.user)
    responses = attempt.responses.select_related('question').all()
    return render(request, 'quiz/results.html', {
        'attempt': attempt,
        'responses': responses,
    })


@login_required
def quiz_history(request):
    """Full quiz history."""
    attempts = QuizAttempt.objects.filter(student=request.user).order_by('-completed_at')
    return render(request, 'quiz/history.html', {'attempts': attempts})

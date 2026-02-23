from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib.admin.views.decorators import staff_member_required
from django.db.models import Count, Avg, Sum
from datetime import date, timedelta
from users.models import Student, Subject
from planner.models import StudySession, ProgressReport, Timetable
from quiz.models import QuizAttempt, Quiz
from planner.ai_service import get_daily_quote



@login_required
def dashboard_home(request):
    """Main student dashboard."""
    student = request.user
    today = date.today()
    week_start = today - timedelta(days=today.weekday())

    # Today's sessions
    timetable = Timetable.objects.filter(student=student, is_active=True).first()
    today_sessions = []
    if timetable:
        today_sessions = timetable.sessions.filter(date=today)

    # Weekly progress
    week_reports = ProgressReport.objects.filter(student=student, date__gte=week_start).order_by('date')
    weekly_hours = sum(r.hours_studied for r in week_reports)
    sessions_today_done = sum(1 for s in today_sessions if s.is_completed)
    sessions_today_total = len(today_sessions)

    # Subjects with progress
    subjects = student.subjects.all()
    subject_data = []
    for sub in subjects:
        total_t = sub.topics.count()
        done_t = sub.topics.filter(is_completed=True).count()
        pct = round((done_t / total_t * 100), 1) if total_t else 0
        subject_data.append({'subject': sub, 'percentage': pct, 'done': done_t, 'total': total_t})

    # Recent quiz attempts
    recent_attempts = QuizAttempt.objects.filter(student=student).order_by('-completed_at')[:5]

    # Chart data (last 7 days)
    chart_labels = []
    chart_data = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        r = ProgressReport.objects.filter(student=student, date=d).first()
        chart_labels.append(d.strftime('%a'))
        chart_data.append(r.hours_studied if r else 0)

    # Leaderboard top 10
    leaderboard = Student.objects.filter(is_active=True).order_by('-total_points')[:10]

    quote = get_daily_quote()

    return render(request, 'dashboard/home.html', {
        'student': student,
        'today': today,
        'today_sessions': today_sessions,
        'sessions_today_done': sessions_today_done,
        'sessions_today_total': sessions_today_total,
        'weekly_hours': round(weekly_hours, 1),
        'subjects': subject_data,
        'recent_attempts': recent_attempts,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
        'leaderboard': leaderboard,
        'quote': quote,
        'timetable': timetable,
    })


@staff_member_required
def admin_dashboard(request):
    """Admin analytics dashboard."""
    total_students = Student.objects.filter(is_staff=False).count()
    total_quizzes = Quiz.objects.count()
    total_attempts = QuizAttempt.objects.count()
    avg_score = QuizAttempt.objects.aggregate(avg=Avg('percentage'))['avg'] or 0

    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    active_this_week = ProgressReport.objects.filter(
        date__gte=week_start
    ).values('student').distinct().count()

    # Top performers
    top_students = Student.objects.filter(is_staff=False).order_by('-total_points')[:10]

    # Quiz difficulty distribution
    diff_counts = Quiz.objects.values('difficulty').annotate(count=Count('id'))

    # Sessions per day (last 7 days)
    daily_sessions = []
    for i in range(6, -1, -1):
        d = today - timedelta(days=i)
        c = StudySession.objects.filter(date=d, is_completed=True).count()
        daily_sessions.append({'date': d.strftime('%b %d'), 'count': c})

    return render(request, 'dashboard/admin.html', {
        'total_students': total_students,
        'total_quizzes': total_quizzes,
        'total_attempts': total_attempts,
        'avg_score': round(avg_score, 1),
        'active_this_week': active_this_week,
        'top_students': top_students,
        'diff_counts': list(diff_counts),
        'daily_sessions': daily_sessions,
    })


import csv
from django.http import HttpResponse

@staff_member_required
def export_student_report(request):
    """Export student progress data as CSV."""
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = f'attachment; filename="student_report_{date.today()}.csv"'
    
    writer = csv.writer(response)
    writer.writerow(['Username', 'Total Points', 'Streak', 'Subjects Count', 'Quizzes Taken'])
    
    students = Student.objects.filter(is_staff=False).annotate(
        subj_count=Count('subjects', distinct=True),
        quiz_count=Count('quiz_attempts', distinct=True)
    )
    
    for s in students:
        writer.writerow([s.username, s.total_points, s.streak_days, s.subj_count, s.quiz_count])
        
    return response


@login_required
def leaderboard_view(request):
    """Public student leaderboard."""
    students = Student.objects.filter(is_active=True, is_staff=False).order_by('-total_points')[:50]
    return render(request, 'dashboard/leaderboard.html', {'students': students, 'current_user': request.user})

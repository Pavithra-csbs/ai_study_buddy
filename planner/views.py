from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone
from datetime import date, datetime
from .models import Timetable, StudySession, Topic, ProgressReport, PomodoroSession
from users.models import Subject
from .ai_service import generate_timetable_ai, get_daily_quote
import json


@login_required
def timetable_home(request):
    """Show active timetable with today's sessions."""
    timetable = Timetable.objects.filter(student=request.user, is_active=True).first()
    today = date.today()
    today_sessions = []
    upcoming_sessions = []

    if timetable:
        today_sessions = timetable.sessions.filter(date=today)
        upcoming_sessions = timetable.sessions.filter(date__gt=today).order_by('date')[:6]

    subjects = request.user.subjects.all()
    quote = get_daily_quote()

    return render(request, 'planner/timetable.html', {
        'timetable': timetable,
        'today_sessions': today_sessions,
        'upcoming_sessions': upcoming_sessions,
        'subjects': subjects,
        'quote': quote,
        'today': today,
    })


@login_required
def generate_timetable(request):
    """Generate AI timetable for the student."""
    subjects = request.user.subjects.all()
    if not subjects:
        messages.warning(request, 'Please add at least one subject before generating a timetable.')
        return redirect('users:profile')

    # Deactivate old timetables
    Timetable.objects.filter(student=request.user, is_active=True).update(is_active=False)

    sessions_data = generate_timetable_ai(request.user, subjects)
    today = date.today()

    if not sessions_data:
        messages.error(request, 'Could not generate timetable. Please try again.')
        return redirect('planner:timetable')

    # Find date range
    dates = [datetime.strptime(s['day'], '%Y-%m-%d').date() for s in sessions_data]
    timetable = Timetable.objects.create(
        student=request.user,
        title=f'Study Plan — {today.strftime("%B %d, %Y")}',
        start_date=min(dates),
        end_date=max(dates),
        is_active=True,
    )

    subject_map = {s.name.lower(): s for s in subjects}

    for s in sessions_data:
        session_date = datetime.strptime(s['day'], '%Y-%m-%d').date()
        matched_subject = subject_map.get(s['subject'].lower())
        if not matched_subject:
            matched_subject = subjects.first()

        start_time = None
        try:
            start_time = datetime.strptime(s.get('start_time', '09:00'), '%H:%M').time()
        except ValueError:
            pass

        StudySession.objects.create(
            timetable=timetable,
            subject=matched_subject,
            date=session_date,
            start_time=start_time,
            duration_hours=float(s.get('duration_hours', 1.5)),
            notes=s.get('topic', ''),
        )

    # Award points
    request.user.total_points += 10
    request.user.save()

    messages.success(request, f'✨ AI Timetable generated with {len(sessions_data)} sessions!')
    return redirect('planner:timetable')


@login_required
def mark_session_complete(request, session_id):
    """Mark a study session as complete."""
    session = get_object_or_404(StudySession, id=session_id, timetable__student=request.user)
    session.is_completed = not session.is_completed
    session.save()

    # Update or create progress report
    today = date.today()
    report, _ = ProgressReport.objects.get_or_create(student=request.user, date=today)
    completed = StudySession.objects.filter(
        timetable__student=request.user, date=today, is_completed=True
    ).count()
    total = StudySession.objects.filter(timetable__student=request.user, date=today).count()
    report.sessions_completed = completed
    report.sessions_total = total
    report.hours_studied = sum(
        s.duration_hours for s in StudySession.objects.filter(
            timetable__student=request.user, date=today, is_completed=True
        )
    )
    report.save()

    if session.is_completed:
        request.user.total_points += 5
        request.user.save()

    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'completed': session.is_completed, 'points': request.user.total_points})
    return redirect('planner:timetable')


@login_required
def progress_view(request):
    """Show weekly and overall progress."""
    from datetime import timedelta
    today = date.today()
    week_start = today - timedelta(days=today.weekday())
    week_reports = ProgressReport.objects.filter(
        student=request.user, date__gte=week_start
    ).order_by('date')

    subjects = request.user.subjects.all()
    subject_progress = []
    for sub in subjects:
        topics_total = sub.topics.count()
        topics_done = sub.topics.filter(is_completed=True).count()
        pct = round((topics_done / topics_total * 100), 1) if topics_total else 0
        subject_progress.append({
            'subject': sub,
            'topics_total': topics_total,
            'topics_done': topics_done,
            'percentage': pct
        })

    # Chart data
    chart_labels = [r.date.strftime('%a %d') for r in week_reports]
    chart_data = [r.hours_studied for r in week_reports]

    return render(request, 'planner/progress.html', {
        'week_reports': week_reports,
        'subject_progress': subject_progress,
        'chart_labels': chart_labels,
        'chart_data': chart_data,
    })


@login_required
def topics_view(request, subject_id):
    """View and manage topics for a subject."""
    subject = get_object_or_404(Subject, id=subject_id, student=request.user)
    topics = subject.topics.all()

    if request.method == 'POST':
        title = request.POST.get('title', '').strip()
        estimated = request.POST.get('estimated_hours', 1.0)
        if title:
            Topic.objects.create(
                subject=subject, title=title,
                estimated_hours=float(estimated),
                order=topics.count()
            )
            messages.success(request, f'Topic "{title}" added!')
        return redirect('planner:topics', subject_id=subject_id)

    return render(request, 'planner/topics.html', {'subject': subject, 'topics': topics})


@login_required
def toggle_topic(request, topic_id):
    """Toggle topic completion."""
    topic = get_object_or_404(Topic, id=topic_id, subject__student=request.user)
    topic.is_completed = not topic.is_completed
    if topic.is_completed:
        topic.completed_at = timezone.now()
        request.user.total_points += 3
        request.user.save()
    else:
        topic.completed_at = None
    topic.save()
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'status': 'ok', 'completed': topic.is_completed})
    return redirect('planner:topics', subject_id=topic.subject.id)


@login_required
def log_pomodoro(request):
    """Log a completed Pomodoro session via AJAX."""
    if request.method == 'POST':
        data = json.loads(request.body)
        subject_id = data.get('subject_id')
        duration = data.get('duration', 25)
        subject = None
        if subject_id:
            subject = Subject.objects.filter(id=subject_id, student=request.user).first()
        PomodoroSession.objects.create(
            student=request.user, subject=subject,
            duration_minutes=duration, is_completed=True
        )
        request.user.total_points += 2
        request.user.save()
        return JsonResponse({'status': 'ok', 'points': request.user.total_points})
    return JsonResponse({'status': 'error'}, status=400)

from django.db import models
from users.models import Student, Subject


class Topic(models.Model):
    """A single topic within a subject."""
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='topics')
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    estimated_hours = models.FloatField(default=1.0)
    is_completed = models.BooleanField(default=False)
    completed_at = models.DateTimeField(null=True, blank=True)
    order = models.IntegerField(default=0)

    class Meta:
        ordering = ['order', 'title']

    def __str__(self):
        return f"{self.title} ({self.subject.name})"


class Timetable(models.Model):
    """AI-generated study timetable for a student."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='timetables')
    title = models.CharField(max_length=200, default='My Study Plan')
    start_date = models.DateField()
    end_date = models.DateField()
    generated_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)
    ai_prompt_used = models.TextField(blank=True)

    class Meta:
        ordering = ['-generated_at']

    def __str__(self):
        return f"{self.student.username}'s Timetable ({self.start_date} to {self.end_date})"

    def total_sessions(self):
        return self.sessions.count()


class StudySession(models.Model):
    """A single day's study session within a timetable."""
    DAY_CHOICES = [
        ('MON', 'Monday'), ('TUE', 'Tuesday'), ('WED', 'Wednesday'),
        ('THU', 'Thursday'), ('FRI', 'Friday'), ('SAT', 'Saturday'), ('SUN', 'Sunday'),
    ]
    timetable = models.ForeignKey(Timetable, on_delete=models.CASCADE, related_name='sessions')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    topic = models.ForeignKey(Topic, on_delete=models.SET_NULL, null=True, blank=True)
    date = models.DateField()
    day_of_week = models.CharField(max_length=3, choices=DAY_CHOICES, blank=True)
    start_time = models.TimeField(null=True, blank=True)
    duration_hours = models.FloatField(default=1.0)
    is_completed = models.BooleanField(default=False)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['date', 'start_time']

    def save(self, *args, **kwargs):
        if self.date:
            self.day_of_week = self.date.strftime('%a').upper()[:3]
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.subject.name} on {self.date}"


class ProgressReport(models.Model):
    """Daily snapshot of a student's study progress."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='progress_reports')
    date = models.DateField()
    sessions_completed = models.IntegerField(default=0)
    sessions_total = models.IntegerField(default=0)
    topics_completed = models.IntegerField(default=0)
    hours_studied = models.FloatField(default=0.0)
    points_earned = models.IntegerField(default=0)

    class Meta:
        unique_together = ['student', 'date']
        ordering = ['-date']

    def __str__(self):
        return f"{self.student.username} - {self.date}"

    @property
    def completion_percentage(self):
        if self.sessions_total == 0:
            return 0
        return round((self.sessions_completed / self.sessions_total) * 100, 1)


class PomodoroSession(models.Model):
    """Record of Pomodoro timer sessions."""
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='pomodoro_sessions')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    duration_minutes = models.IntegerField(default=25)
    is_completed = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.student.username} Pomodoro {self.started_at.date()}"

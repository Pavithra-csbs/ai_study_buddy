from django.db import models
from django.contrib.auth.models import AbstractUser


class Student(AbstractUser):
    """Extended user model for students."""
    SEMESTER_CHOICES = [(i, f'Semester {i}') for i in range(1, 9)]

    bio = models.TextField(blank=True)
    semester = models.IntegerField(choices=SEMESTER_CHOICES, default=1)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True)
    dark_mode = models.BooleanField(default=False)
    total_points = models.IntegerField(default=0)
    streak_days = models.IntegerField(default=0)
    last_active = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Student'

    def __str__(self):
        return self.username

    def get_rank(self):
        """Return student rank based on total_points."""
        rank = Student.objects.filter(total_points__gt=self.total_points).count() + 1
        return rank


class Subject(models.Model):
    """Subjects associated with a student."""
    PRIORITY_CHOICES = [
        ('H', 'High'),
        ('M', 'Medium'),
        ('L', 'Low'),
    ]
    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='subjects')
    name = models.CharField(max_length=100)
    exam_date = models.DateField(null=True, blank=True)
    priority = models.CharField(max_length=1, choices=PRIORITY_CHOICES, default='M')
    difficulty = models.IntegerField(default=5, help_text='Scale 1–10')
    color = models.CharField(max_length=7, default='#667eea')  # hex color
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['exam_date', 'name']

    def __str__(self):
        return f"{self.name} ({self.student.username})"

    def days_until_exam(self):
        from datetime import date
        if self.exam_date:
            return (self.exam_date - date.today()).days
        return None

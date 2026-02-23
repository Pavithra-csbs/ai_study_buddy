from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from .models import Student, Subject


class StudentRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    semester = forms.ChoiceField(choices=[(i, f'Semester {i}') for i in range(1, 9)])
    bio = forms.CharField(widget=forms.Textarea(attrs={'rows': 3}), required=False)

    class Meta:
        model = Student
        fields = ['username', 'email', 'first_name', 'last_name', 'semester', 'bio', 'password1', 'password2']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})


class StudentLoginForm(AuthenticationForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'})


class StudentProfileForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['first_name', 'last_name', 'email', 'bio', 'semester', 'phone', 'profile_picture', 'dark_mode']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 3, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            if not isinstance(field.widget, forms.CheckboxInput):
                field.widget.attrs.update({'class': 'form-control'})


class SubjectForm(forms.ModelForm):
    COLORS = [
        '#667eea', '#f093fb', '#4facfe', '#43e97b',
        '#fa709a', '#a18cd1', '#fda085', '#f5576c',
    ]

    class Meta:
        model = Subject
        fields = ['name', 'exam_date', 'priority', 'difficulty', 'color']
        widgets = {
            'exam_date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'difficulty': forms.NumberInput(attrs={'min': 1, 'max': 10, 'class': 'form-control'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name, field in self.fields.items():
            if name not in ['exam_date', 'difficulty']:
                field.widget.attrs.update({'class': 'form-control'})

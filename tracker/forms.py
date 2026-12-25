from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.utils import timezone
from .models import Plan, Assignment, WorkoutLog


class UsernameForm(forms.Form):
    username = forms.RegexField(r'^[a-zA-Z0-9_]+$', min_length=3, max_length=20,
                                error_messages={'invalid': 'Use letters, numbers or underscores.'})

    def clean_username(self):
        name = self.cleaned_data['username']
        if User.objects.filter(username__iexact=name).exists():
            raise forms.ValidationError('Username already taken.')
        return name


class SignupForm(UsernameForm, UserCreationForm):
    first_name = forms.CharField(label='Full name', max_length=60, required=False)
    email = forms.EmailField(max_length=254)
    password1 = forms.RegexField(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*[0-9]).{8,}$',
                                 label='Password', widget=forms.PasswordInput, strip=False,
                                 error_messages={'invalid': 'Use 8+ characters with uppercase, lowercase and a number.'})

    class Meta:
        model = User
        fields = ['username', 'first_name', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError('Email already registered.')
        return email


class LoginForm(AuthenticationForm):
    def clean_username(self):
        name = self.cleaned_data['username']
        user = User.objects.filter(username__iexact=name).first()
        return user.username if user else name


class PlanForm(forms.ModelForm):
    class Meta:
        model = Plan
        exclude = ['creator']
        widgets = {'description': forms.Textarea(attrs={'rows': 4})}

    def clean_name(self):
        name = self.cleaned_data['name']
        if Plan.objects.filter(name__iexact=name).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError('This plan name is already used.')
        return name


class SearchForm(forms.Form):
    id = forms.IntegerField(label='Plan ID', required=False, min_value=1, max_value=2**63-1)
    name = forms.CharField(required=False, max_length=60)
    type = forms.ChoiceField(required=False, choices=[('', 'All types')] + Plan.TYPES)
    level = forms.ChoiceField(required=False, choices=[('', 'All levels')] + Plan.LEVELS)
    duration = forms.IntegerField(label='Max minutes', required=False, min_value=1, max_value=300)


class DateInput(forms.DateInput):
    input_type = 'date'


class AssignmentForm(forms.ModelForm):
    class Meta:
        model = Assignment
        fields = '__all__'
        widgets = {'start_date': DateInput, 'due_date': DateInput, 'notes': forms.Textarea(attrs={'rows': 2})}

    def clean(self):
        data = super().clean()
        start, due = data.get('start_date'), data.get('due_date')
        if start and due and due < start:
            self.add_error('due_date', 'Due date cannot be before start date.')
        # They can get the same plan again after finishing it.
        if Assignment.objects.filter(user=data.get('user'), plan=data.get('plan'), log=None).exists():
            raise forms.ValidationError('This user still has this plan assigned.')


class LogForm(forms.ModelForm):
    class Meta:
        model = WorkoutLog
        fields = ['date', 'duration', 'difficulty', 'notes']
        widgets = {'date': DateInput, 'notes': forms.Textarea(attrs={'rows': 2})}

    def clean_date(self):
        date = self.cleaned_data['date']
        if date > timezone.localdate():
            raise forms.ValidationError('Choose today or an earlier date.')
        if date < self.instance.assignment.start_date:
            raise forms.ValidationError('Date cannot be before the start date.')
        return date


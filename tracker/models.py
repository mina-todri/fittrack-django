from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator, MinValueValidator, MaxValueValidator


class Plan(models.Model):
    TYPES = [('cardio', 'Cardio'), ('strength', 'Strength'), ('flexibility', 'Flexibility')]
    LEVELS = [('beginner', 'Beginner'), ('intermediate', 'Intermediate'), ('expert', 'Expert')]

    name = models.CharField(max_length=60, unique=True, validators=[MinLengthValidator(3)])
    type = models.CharField(max_length=15, choices=TYPES)
    level = models.CharField(max_length=15, choices=LEVELS)
    duration = models.IntegerField('Duration (minutes)', validators=[MinValueValidator(5), MaxValueValidator(300)])
    calories = models.IntegerField(blank=True, null=True, validators=[MinValueValidator(0), MaxValueValidator(5000)])
    equipment = models.CharField(max_length=100, blank=True)
    description = models.TextField(max_length=500, validators=[MinLengthValidator(20)])
    creator = models.ForeignKey(User, on_delete=models.PROTECT)

    def __str__(self):
        return f'{self.id} - {self.name}'


class Assignment(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'is_staff': False, 'is_active': True})
    plan = models.ForeignKey(Plan, on_delete=models.CASCADE)
    start_date = models.DateField()
    due_date = models.DateField()
    notes = models.TextField(max_length=300, blank=True)


class WorkoutLog(models.Model):
    # Each assignment can only be logged once.
    assignment = models.OneToOneField(Assignment, on_delete=models.CASCADE, related_name='log')
    date = models.DateField('Completion date')
    duration = models.IntegerField('Actual minutes', validators=[MinValueValidator(1), MaxValueValidator(600)])
    difficulty = models.IntegerField(choices=[(i, f'{i} / 5') for i in range(1, 6)])
    notes = models.TextField(max_length=300, blank=True)

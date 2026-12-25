from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from .forms import SignupForm, UsernameForm, SearchForm, PlanForm, AssignmentForm, LogForm
from .models import Plan, Assignment, WorkoutLog

admin_only = user_passes_test(lambda user: user.is_authenticated and user.is_staff, login_url="plans")
user_only = user_passes_test(lambda user: user.is_authenticated and not user.is_staff, login_url="plans")


def home(request):
    if request.user.is_authenticated:
        return redirect('plans')
    return render(request, 'home.html')


def signup(request):
    if request.user.is_authenticated:
        return redirect('plans')
    form = SignupForm(request.POST if request.method == 'POST' else None)
    if form.is_valid():
        user = form.save(commit=False)

        user.save()
        messages.success(request, 'Account created. You can log in now.')
        return redirect('login')
    return render(request, 'signup.html', {'form': form})


def check_username(request):
    if request.user.is_authenticated:
        return JsonResponse({'message': 'Please log out first.'}, status=403)
    form = UsernameForm(request.GET)
    if not form.is_valid():
        return JsonResponse({'message': form.errors['username'][0]}, status=400)
    return JsonResponse({'message': 'Username available.'})


@login_required
def plans(request):
    form = SearchForm(request.GET)
    results = Plan.objects.all().order_by('id')
    if form.is_valid():
        data = form.cleaned_data
        for field in ['id', 'type', 'level']:
            if data[field]:
                results = results.filter(**{field: data[field]})
        if data['name']:
            results = results.filter(name__icontains=data['name'])
        if data['duration']:
            results = results.filter(duration__lte=data['duration'])
    else:
        results = Plan.objects.none()

    # For live search we only send the list.
    page = 'results.html' if request.GET.get('ajax') else 'plans.html'
    return render(request, page, {'form': form, 'plans': results})


@login_required
def details(request, pk):
    plan = get_object_or_404(Plan, pk=pk)
    mine = Assignment.objects.filter(user=request.user, plan=plan)
    status = ''
    if mine.exists():
        status = 'Assigned' if mine.filter(log=None).exists() else 'Completed'
    return render(request, 'details.html', {'plan': plan, 'status': status})


@admin_only
def plan_form(request, pk=None):
    plan = get_object_or_404(Plan, pk=pk) if pk else Plan(creator=request.user)
    form = PlanForm(request.POST if request.method == 'POST' else None, instance=plan)
    if form.is_valid():
        form.save()
        return redirect('plans')
    return render(request, 'plan_form.html', {'form': form, 'plan': plan})


@admin_only
def delete_plan(request, pk):
    plan = get_object_or_404(Plan, pk=pk)
    if request.method == 'POST':
        plan.delete()
        return redirect('plans')
    return render(request, 'delete.html', {'plan': plan})


@admin_only
def assign(request):
    form = AssignmentForm(request.POST if request.method == 'POST' else None)
    if form.is_valid():
        form.save()
        messages.success(request, 'Plan assigned.')
        return redirect('assign')
    assignments = Assignment.objects.select_related('user', 'plan', 'log').order_by('-id')
    return render(request, 'assign.html', {'form': form, 'assignments': assignments})


@user_only
def workouts(request):
    pending = Assignment.objects.filter(user=request.user, log=None).select_related('plan')
    return render(request, 'workouts.html', {'assignments': pending})


@user_only
def log_workout(request, pk):
    assignment = get_object_or_404(Assignment, pk=pk, user=request.user, log=None)
    log = WorkoutLog(assignment=assignment)
    form = LogForm(request.POST if request.method == 'POST' else None, instance=log)
    if form.is_valid():
        form.save()
        messages.success(request, 'Workout saved.')
        return redirect('history')
    return render(request, 'log.html', {'form': form, 'assignment': assignment})


@user_only
def history(request):
    logs = WorkoutLog.objects.filter(assignment__user=request.user).select_related('assignment__plan')
    return render(request, 'history.html', {'logs': logs.order_by('-date', '-id')})


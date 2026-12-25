from django.urls import path
from django.contrib.auth.views import LoginView, LogoutView
from tracker import views
from tracker.forms import LoginForm

urlpatterns = [
    path('', views.home, name='home'),
    path('signup/', views.signup, name='signup'),
    path('check-username/', views.check_username, name='check_username'),
    path('login/', LoginView.as_view(template_name='login.html', authentication_form=LoginForm,
                                     redirect_authenticated_user=True), name='login'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('plans/', views.plans, name='plans'),
    path('plans/<int:pk>/', views.details, name='details'),
    path('plans/add/', views.plan_form, name='add'),
    path('plans/<int:pk>/edit/', views.plan_form, name='edit'),
    path('plans/<int:pk>/delete/', views.delete_plan, name='delete'),
    path('assign/', views.assign, name='assign'),
    path('workouts/', views.workouts, name='workouts'),
    path('workouts/<int:pk>/', views.log_workout, name='log'),
    path('history/', views.history, name='history'),
]

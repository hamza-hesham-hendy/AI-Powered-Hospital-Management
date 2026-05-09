from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('prompt-dashboard/', views.prompt_dashboard, name = 'prompt_dashboard'),

    path('departments/', views.department_list, name='departments'),
    path('doctors/', views.doctors_list, name='doctors'),
    path('patients/', views.patients_list, name='patients'),
    path('appointments/', views.appointments_list, name='appointments'),
    path('ai-predictions/', views.ai_predictions, name='ai_predictions'),

    path('add-department/', views.add_department, name='add_department'),
    path('add-doctor/', views.add_doctor, name='add_doctor'),
    path('add-patient/', views.add_patient, name='add_patient'),
    path('add-appointment/', views.add_appointment, name='add_appointment'),

    path('register/', views.register_form, name='register'),
    path('login/', auth_views.LoginView.as_view(template_name='hospital/login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
]
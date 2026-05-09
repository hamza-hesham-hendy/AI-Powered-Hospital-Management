from django.contrib import admin
from .models import *

# Register your models here.

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('patient', 'doctor', 'date_time', 'status')
    list_filter = ('status', 'doctor', 'date_time')

@admin.register(AIPrediction)
class AIPredictionAdmin(admin.ModelAdmin):
    list_display = ('appointment', 'status', 'token_counts', 'created_at')
    list_filter = ('status', 'created_at')

@admin.register(Department)
class DepartmentAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('name', 'specialty', 'department', 'email')
    list_filter = ('department', 'specialty')
    search_fields = ('name', 'email')

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('name', 'date_of_birth', 'phone')
    search_fields = ('name', 'phone')

@admin.register(Prompt)
class PromptAdmin(admin.ModelAdmin):
    list_display = ('user', 'created_at')
    search_fields = ('text',)

@admin.register(AIResponse)
class AIResponseAdmin(admin.ModelAdmin):
    list_display = ('prompt', 'status', 'token_counts', 'created_at')
    list_filter = ('status',)
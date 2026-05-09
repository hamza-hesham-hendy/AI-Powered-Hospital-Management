# from http import client
from django.shortcuts import render, redirect
from .models import *
from .forms import *

from django.shortcuts import render, redirect
from django.db.models import Count
from django.db.models.functions import TruncDate
from django.contrib.auth import login
from django.contrib import messages
import json
import time

from django.contrib.auth.decorators import login_required

from .models import Department, Doctor, Patient, Appointment, AIPrediction
from .forms import DepartmentForm, DoctorForm, PatientForm, AppointmentForm

import os
from dotenv import load_dotenv
from google import genai
load_dotenv()

client = genai.Client(api_key=os.getenv('AI_MODEL_API_KEY'))


@login_required
def dashboard(request):

    # --------------------
    # Basic counts
    # --------------------
    total_departments = Department.objects.count()
    total_doctors = Doctor.objects.count()
    total_patients = Patient.objects.count()
    total_appointments = Appointment.objects.count()

    # --------------------
    # Appointment status breakdown
    # --------------------
    scheduled = Appointment.objects.filter(status="Scheduled").count()
    completed = Appointment.objects.filter(status="Completed").count()
    canceled = Appointment.objects.filter(status="Canceled").count()

    # --------------------
    # Daily appointments (chart)
    # --------------------
    daily_appointments = (
        Appointment.objects
        .annotate(date=TruncDate('date_time'))
        .values('date')
        .annotate(count=Count('id'))
        .order_by('date')
    )

    dates_list = [item['date'].strftime("%Y-%m-%d") for item in daily_appointments]
    counts_list = [item['count'] for item in daily_appointments]

    dates = json.dumps(dates_list)
    counts = json.dumps(counts_list)

    # --------------------
    # Top doctors (top 5)
    # --------------------
    top_doctors = (
        Doctor.objects
        .annotate(num=Count('appointment'))
        .order_by('-num')[:5]
    )

    # --------------------
    # Department distribution
    # --------------------
    dept_data = (
        Department.objects
        .annotate(num=Count('doctor'))
        .values('name', 'num')
    )

    dept_names_list = [d['name'] for d in dept_data]
    dept_counts_list = [d['num'] for d in dept_data]

    dept_names = json.dumps(dept_names_list)
    dept_counts = json.dumps(dept_counts_list)

    # --------------------
    # Recent activity
    # --------------------
    recent_appointments = Appointment.objects.select_related('doctor', 'patient').order_by('-date_time')[:5]
    recent_predictions = AIPrediction.objects.select_related('appointment__patient').order_by('-created_at')[:5]

    return render(request, 'hospital/dashboard.html', {
        "total_departments": total_departments,
        "total_doctors": total_doctors,
        "total_patients": total_patients,
        "total_appointments": total_appointments,

        "scheduled": scheduled,
        "completed": completed,
        "canceled": canceled,

        "dates": dates,
        "counts": counts,

        "dept_names": dept_names,
        "dept_counts": dept_counts,

        "top_doctors": top_doctors,
        "recent_appointments": recent_appointments,
        "recent_predictions": recent_predictions,
    })
    
def prompt_dashboard(request):
    if request.user.is_authenticated:
        user = request.user
        prompts = Prompt.objects.filter(user=user).order_by('-created_at')
    else:
        user = None
        prompts = Prompt.objects.filter(user__isnull=True).order_by('-created_at')
        
    form = PromptForm(request.POST or None)
    if form.is_valid():
        new_prompt = form.save(commit=False)
        new_prompt.user = user
        new_prompt.save()
        try:
            # Wrap the user's prompt with strict instructions so the AI gives a proper prediction
            ai_instructions = (
                "You are an AI Hospital Assistant. The user will provide symptoms. "
                "1. Provide a balanced, concise prediction. List the most common and likely routine diagnoses first. "
                "2. However, if the symptoms are classic 'red flags' for a life-threatening emergency (e.g., left arm or chest pain for a heart attack, sudden severe headache for a stroke), you MUST mention it as a serious possibility. "
                "3. Keep the tone calm and measured. Do not cause unnecessary panic, but do not hide severe risks if they are clinically relevant. "
                "4. Always end your response by stating that you are an AI and the patient must consult a doctor. "
                "5. Do not use any markdown formatting, asterisks, or bold text. Reply in plain text only.\n\n"
                f"Patient Symptoms: {new_prompt.text}"
            )
            
            response = client.models.generate_content(
                model = "gemini-2.5-flash",
                contents = [ai_instructions]
            )
            ai_text = response.text
            total_tokens = response.usage_metadata.total_token_count

            AIResponse.objects.create(
                prompt = new_prompt,
                generated_text = ai_text,
                token_counts = total_tokens,
                status = "SUCCESS",
                rating = 0,
            )
            messages.success(request,"Prompt excuted successfully")

        except Exception as e:
            AIResponse.objects.create(
                prompt = new_prompt,
                generated_text = str(e),
                token_counts = 0,
                status = "FAILED",
                rating = 0,
            )
            messages.error(request,"Error in excuting the prompt")

        return redirect("prompt_dashboard")
    return render(request, 'hospital/prompt_dashboard.html', {'prompts': prompts, 'form': form})


@login_required
def department_list(request):
    return render(request, 'hospital/departments.html', {
        'departments': Department.objects.all()
    })

@login_required
def doctors_list(request):
    doctors = Doctor.objects.annotate(
        appt_count=Count('appointment'),
        joined_at=models.Min('appointment__date_time')
    )
    return render(request, 'hospital/doctors.html', {
        'doctors': doctors
    })

@login_required
def patients_list(request):
    patients = Patient.objects.annotate(appt_count=Count('appointment'))
    return render(request, 'hospital/patients.html', {
        'patients': patients
    })

@login_required
def appointments_list(request):
    return render(request, 'hospital/appointments.html', {
        'appointments': Appointment.objects.all()
    })
    
@login_required
def ai_predictions(request):
    predictions = AIPrediction.objects.select_related(
        'appointment__doctor',
        'appointment__patient'
    ).order_by('-created_at')

    return render(request, 'hospital/ai_predictions.html', {
        'predictions': predictions
    })




@login_required
def add_department(request):
    form = DepartmentForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('departments')

    return render(request, 'hospital/form.html', {
        'form': form,
        'title': 'Add Department'
    })


@login_required
def add_doctor(request):
    form = DoctorForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('doctors')

    return render(request, 'hospital/form.html', {
        'form': form,
        'title': 'Add Doctor'
    })


@login_required
def add_patient(request):
    form = PatientForm(request.POST or None)

    if form.is_valid():
        form.save()
        return redirect('patients')

    return render(request, 'hospital/form.html', {
        'form': form,
        'title': 'Add Patient'
    })


@login_required
def add_appointment(request):
    form = AppointmentForm(request.POST or None)

    if form.is_valid():
        appointment = form.save(commit=False)
        appointment.save()

        try:
            start_time = time.time()
            prompt = f"Based on the following symptoms, provide a short predicted diagnosis (max 255 chars). Only provide the diagnosis text:\n{appointment.reason}"
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[prompt]
            )
            latency = (time.time() - start_time) * 1000
            diagnosis = response.text[:255]
            tokens = response.usage_metadata.total_token_count

            AIPrediction.objects.create(
                appointment=appointment,
                predicted_diagnosis=diagnosis,
                confidence_score=0.9,
                model_version="gemini-2.5-flash",
                status="SUCCESS",
                latency_ms=latency,
                token_counts=tokens
            )
            messages.success(request, "Appointment and AI Prediction generated successfully.")
        except Exception as e:
            AIPrediction.objects.create(
                appointment=appointment,
                predicted_diagnosis="Failed to generate diagnosis",
                confidence_score=0.0,
                model_version="gemini-2.5-flash",
                status="FAILED",
                error_message=str(e),
                latency_ms=0.0,
                token_counts=0
            )
            messages.error(request, "Appointment saved, but AI Prediction failed.")
            
        return redirect('dashboard')

    return render(request, 'hospital/form.html', {
        'form': form,
        'title': 'Add Appointment'
    })

def register_form(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request,user)
        return redirect('dashboard')
    return render(request, 'hospital/register.html', {'form': form})
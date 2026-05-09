from django.db import models
from django.db.models.functions import Lower
from django.core.validators import RegexValidator
from django.core.validators import MinValueValidator, MaxValueValidator
from django.contrib.auth.models import User



# Create your models here.
class Department(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField()

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Doctor(models.Model):
    name = models.CharField(max_length=100)
    specialty = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    department = models.ForeignKey(Department, on_delete=models.PROTECT)
    
    class Meta:
        ordering = ['name']
        
    def __str__(self):
        return f"Dr. {self.name} ({self.specialty})"


class Patient(models.Model):
    name = models.CharField(max_length=100)
    date_of_birth = models.DateField()
    phone = models.CharField(
    max_length=15,
    validators=[RegexValidator(r'^\+?1?\d{9,15}$')]
    )

    class Meta:
        ordering = ['name']
        constraints = [
            models.UniqueConstraint(
                Lower('name'), 'date_of_birth', 
                name='unique_patient_case_insensitive'
            )
        ]
        
    def __str__(self):
        return self.name


class Appointment(models.Model):
    STATUS_CHOICES = [
        ('Scheduled', 'Scheduled'),
        ('Completed', 'Completed'),
        ('Canceled', 'Canceled'),
    ]
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    date_time = models.DateTimeField()
    reason = models.TextField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Scheduled')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date_time']
        constraints = [
            models.UniqueConstraint(
                fields=['doctor', 'date_time'], 
                name='unique_doctor_schedule'
            )
        ]

    def __str__(self):
        return f"{self.patient.name} with Dr. {self.doctor.name} on {self.date_time}"

class Prompt(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="prompts", null=True, blank=True)
    text = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        username = self.user.username if self.user else "Guest"
        return f"{username} - {self.created_at}"

class AIResponse(models.Model):
    prompt = models.ForeignKey(Prompt, on_delete=models.CASCADE, related_name="responses")
    generated_text = models.TextField()
    token_counts = models.IntegerField()
    status = models.CharField(max_length=50)
    rating = models.IntegerField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Response to {self.prompt.text[:20]}..."

class AIPrediction(models.Model):
    STATUS_CHOICES = [
        ('SUCCESS', 'Success'),
        ('FAILED', 'Failed'),
    ]
    
    appointment = models.ForeignKey('Appointment', on_delete=models.CASCADE, related_name='predictions')
    predicted_diagnosis = models.CharField(max_length=255)
    confidence_score = models.FloatField(validators=[MinValueValidator(0.0), MaxValueValidator(1.0)])
    model_version = models.CharField(max_length=50)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='SUCCESS')
    error_message = models.TextField(blank=True, null=True)
    latency_ms = models.FloatField()
    token_counts = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"Prediction for appointment {self.appointment_id}"
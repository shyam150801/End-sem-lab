from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator, RegexValidator
from django.utils import timezone
import uuid


class Company(models.Model):
    """Model representing a company"""
    name = models.CharField(max_length=255, validators=[MinLengthValidator(2)])
    website = models.URLField(blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True)
    size = models.CharField(max_length=50, blank=True, choices=[
        ('startup', 'Startup (1-10)'),
        ('small', 'Small (11-50)'),
        ('medium', 'Medium (51-200)'),
        ('large', 'Large (201-1000)'),
        ('enterprise', 'Enterprise (1000+)'),
    ])
    description = models.TextField(blank=True)
    logo_url = models.URLField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Companies"
        ordering = ['name']

    def __str__(self):
        return self.name


class Contact(models.Model):
    """Model representing a contact person"""
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='contacts')
    name = models.CharField(max_length=255, validators=[MinLengthValidator(2)])
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, validators=[
        RegexValidator(
            regex=r'^\+?1?\d{9,15}$',
            message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
        )
    ])
    position = models.CharField(max_length=100, blank=True)
    notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return f"{self.name} - {self.company.name}"


class Application(models.Model):
    """Model representing a job application"""
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('under_review', 'Under Review'),
        ('interview_scheduled', 'Interview Scheduled'),
        ('interviewed', 'Interviewed'),
        ('offer_received', 'Offer Received'),
        ('offer_accepted', 'Offer Accepted'),
        ('offer_declined', 'Offer Declined'),
        ('rejected', 'Rejected'),
        ('withdrawn', 'Withdrawn'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='applications')
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='applications')
    position = models.CharField(max_length=255, validators=[MinLengthValidator(2)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_date = models.DateField(default=timezone.now)
    salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    location = models.CharField(max_length=255, blank=True)
    job_description = models.TextField(blank=True)
    requirements = models.TextField(blank=True)
    benefits = models.TextField(blank=True)
    application_url = models.URLField(blank=True, null=True)
    resume_version = models.CharField(max_length=100, blank=True)
    cover_letter = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-applied_date']

    def __str__(self):
        return f"{self.position} at {self.company.name}"

    @property
    def days_since_applied(self):
        """Calculate days since application was submitted"""
        return (timezone.now().date() - self.applied_date).days


class Interview(models.Model):
    """Model representing an interview"""
    INTERVIEW_TYPES = [
        ('phone', 'Phone'),
        ('video', 'Video'),
        ('in_person', 'In Person'),
        ('technical', 'Technical'),
        ('behavioral', 'Behavioral'),
        ('panel', 'Panel'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='interviews')
    interview_type = models.CharField(max_length=20, choices=INTERVIEW_TYPES)
    scheduled_date = models.DateTimeField()
    location = models.CharField(max_length=255, blank=True)
    meeting_link = models.URLField(blank=True, null=True)
    interviewer_name = models.CharField(max_length=255, blank=True)
    interviewer_email = models.EmailField(blank=True, null=True)
    interviewer_phone = models.CharField(max_length=20, blank=True)
    notes = models.TextField(blank=True)
    questions_asked = models.TextField(blank=True)
    questions_to_ask = models.TextField(blank=True)
    outcome = models.CharField(max_length=50, blank=True, choices=[
        ('pending', 'Pending'),
        ('passed', 'Passed'),
        ('failed', 'Failed'),
        ('cancelled', 'Cancelled'),
        ('rescheduled', 'Rescheduled'),
    ])
    feedback = models.TextField(blank=True)
    follow_up_date = models.DateField(blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-scheduled_date']

    def __str__(self):
        return f"{self.interview_type} interview for {self.application.position}"


class Note(models.Model):
    """Model representing notes for applications or interviews"""
    NOTE_TYPES = [
        ('application', 'Application'),
        ('interview', 'Interview'),
        ('general', 'General'),
        ('follow_up', 'Follow Up'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='notes')
    interview = models.ForeignKey(Interview, on_delete=models.CASCADE, blank=True, null=True, related_name='interview_notes')
    note_type = models.CharField(max_length=20, choices=NOTE_TYPES, default='general')
    title = models.CharField(max_length=255, blank=True)
    content = models.TextField()
    is_important = models.BooleanField(default=False)
    is_private = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title or 'Note'} - {self.application.position}"


class Reminder(models.Model):
    """Model representing reminders for applications"""
    REMINDER_TYPES = [
        ('follow_up', 'Follow Up'),
        ('interview_prep', 'Interview Prep'),
        ('deadline', 'Deadline'),
        ('thank_you', 'Thank You Note'),
        ('status_update', 'Status Update'),
    ]

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='reminders')
    reminder_type = models.CharField(max_length=20, choices=REMINDER_TYPES)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    reminder_date = models.DateTimeField()
    is_completed = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['reminder_date']

    def __str__(self):
        return f"{self.title} - {self.application.position}"

    @property
    def is_overdue(self):
        """Check if reminder is overdue"""
        return timezone.now() > self.reminder_date and not self.is_completed


class ApplicationStatusHistory(models.Model):
    """Model to track status changes for applications"""
    application = models.ForeignKey(Application, on_delete=models.CASCADE, related_name='status_history')
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Application Status History"

    def __str__(self):
        return f"{self.application.position} - {self.old_status} to {self.new_status}"
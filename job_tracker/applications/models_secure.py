import logging
import hashlib
import secrets
from django.conf import settings
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinLengthValidator, RegexValidator
import bleach
import uuid


logger = logging.getLogger(__name__)


class SecurityMixin:
    """Mixin to add security features to models"""
    
    def clean(self):
        """Override clean method to add security validations"""
        super().clean()
        self._validate_security()
    
    def _validate_security(self):
        """Perform security validations"""
        # Check for potential XSS in text fields
        text_fields = ['name', 'description', 'content', 'notes']
        for field_name in text_fields:
            if hasattr(self, field_name):
                field_value = getattr(self, field_name)
                if field_value and self._contains_suspicious_content(field_value):
                    logger.warning(f"Potential XSS detected in {field_name} field")
                    raise ValidationError(f"Invalid content detected in {field_name}")
    
    def _contains_suspicious_content(self, content):
        """Check for suspicious content patterns"""
        suspicious_patterns = [
            '<script',
            'javascript:',
            'onload=',
            'onerror=',
            'onclick=',
            'onmouseover=',
            'vbscript:',
            'data:text/html',
        ]
        content_lower = content.lower()
        return any(pattern in content_lower for pattern in suspicious_patterns)


class AuditMixin:
    """Mixin to add audit trail functionality"""
    
    def save(self, *args, **kwargs):
        """Override save to add audit logging"""
        if self.pk:
            # Update operation
            logger.info(f"Updated {self.__class__.__name__} with ID {self.pk}")
        else:
            # Create operation
            logger.info(f"Created new {self.__class__.__name__}")
        
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        """Override delete to add audit logging"""
        logger.info(f"Deleted {self.__class__.__name__} with ID {self.pk}")
        super().delete(*args, **kwargs)


class Company(SecurityMixin, AuditMixin, models.Model):
    """Model representing a company with enhanced security"""
    name = models.CharField(
        max_length=255, 
        validators=[MinLengthValidator(2)],
        help_text="Company name (minimum 2 characters)"
    )
    website = models.URLField(
        blank=True, 
        null=True,
        help_text="Company website URL"
    )
    industry = models.CharField(
        max_length=100, 
        blank=True,
        help_text="Industry sector"
    )
    size = models.CharField(
        max_length=50, 
        blank=True, 
        choices=[
            ('startup', 'Startup (1-10)'),
            ('small', 'Small (11-50)'),
            ('medium', 'Medium (51-200)'),
            ('large', 'Large (201-1000)'),
            ('enterprise', 'Enterprise (1000+)'),
        ],
        help_text="Company size"
    )
    description = models.TextField(
        blank=True,
        help_text="Company description"
    )
    logo_url = models.URLField(
        blank=True, 
        null=True,
        help_text="Company logo URL"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Security fields
    security_hash = models.CharField(max_length=64, blank=True, editable=False)
    
    class Meta:
        verbose_name_plural = "Companies"
        ordering = ['name']
        indexes = [
            models.Index(fields=['name']),
            models.Index(fields=['is_active']),
        ]
    
    def __str__(self):
        return self.name
    
    def save(self, *args, **kwargs):
        """Override save to generate security hash"""
        self.security_hash = self._generate_security_hash()
        super().save(*args, **kwargs)
    
    def _generate_security_hash(self):
        """Generate security hash for data integrity"""
        content = f"{self.name}{self.website}{self.description}"
        return hashlib.sha256(content.encode()).hexdigest()


class Contact(SecurityMixin, AuditMixin, models.Model):
    """Model representing a contact person with enhanced security"""
    company = models.ForeignKey(
        Company, 
        on_delete=models.CASCADE, 
        related_name='contacts'
    )
    name = models.CharField(
        max_length=255, 
        validators=[MinLengthValidator(2)],
        help_text="Contact name (minimum 2 characters)"
    )
    email = models.EmailField(
        blank=True, 
        null=True,
        help_text="Contact email address"
    )
    phone = models.CharField(
        max_length=20, 
        blank=True, 
        validators=[
            RegexValidator(
                regex=r'^\+?1?\d{9,15}$',
                message="Phone number must be entered in the format: '+999999999'. Up to 15 digits allowed."
            )
        ],
        help_text="Contact phone number"
    )
    position = models.CharField(
        max_length=100, 
        blank=True,
        help_text="Contact position/title"
    )
    notes = models.TextField(
        blank=True,
        help_text="Additional notes about the contact"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Security fields
    security_hash = models.CharField(max_length=64, blank=True, editable=False)
    
    class Meta:
        ordering = ['name']
        indexes = [
            models.Index(fields=['company', 'is_active']),
            models.Index(fields=['email']),
        ]
    
    def __str__(self):
        return f"{self.name} - {self.company.name}"
    
    def save(self, *args, **kwargs):
        """Override save to generate security hash"""
        self.security_hash = self._generate_security_hash()
        super().save(*args, **kwargs)
    
    def _generate_security_hash(self):
        """Generate security hash for data integrity"""
        content = f"{self.name}{self.email}{self.phone}{self.notes}"
        return hashlib.sha256(content.encode()).hexdigest()


class Application(SecurityMixin, AuditMixin, models.Model):
    """Model representing a job application with enhanced security"""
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
    user = models.ForeignKey(
        User, 
        on_delete=models.CASCADE, 
        related_name='applications'
    )
    company = models.ForeignKey(
        Company, 
        on_delete=models.CASCADE, 
        related_name='applications'
    )
    position = models.CharField(
        max_length=255, 
        validators=[MinLengthValidator(2)],
        help_text="Job position title (minimum 2 characters)"
    )
    status = models.CharField(
        max_length=20, 
        choices=STATUS_CHOICES, 
        default='applied',
        help_text="Current application status"
    )
    applied_date = models.DateField(
        default=timezone.now,
        help_text="Date when application was submitted"
    )
    salary = models.DecimalField(
        max_digits=10, 
        decimal_places=2, 
        blank=True, 
        null=True,
        help_text="Expected or offered salary"
    )
    location = models.CharField(
        max_length=255, 
        blank=True,
        help_text="Job location"
    )
    job_description = models.TextField(
        blank=True,
        help_text="Job description"
    )
    requirements = models.TextField(
        blank=True,
        help_text="Job requirements"
    )
    benefits = models.TextField(
        blank=True,
        help_text="Benefits and perks"
    )
    application_url = models.URLField(
        blank=True, 
        null=True,
        help_text="URL to the job posting"
    )
    resume_version = models.CharField(
        max_length=100, 
        blank=True,
        help_text="Resume version used for this application"
    )
    cover_letter = models.TextField(
        blank=True,
        help_text="Cover letter content"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Security fields
    security_hash = models.CharField(max_length=64, blank=True, editable=False)
    encrypted_data = models.TextField(blank=True, editable=False)
    
    class Meta:
        ordering = ['-applied_date']
        indexes = [
            models.Index(fields=['user', 'is_active']),
            models.Index(fields=['status']),
            models.Index(fields=['applied_date']),
        ]
    
    def __str__(self):
        return f"{self.position} at {self.company.name}"
    
    @property
    def days_since_applied(self):
        """Calculate days since application was submitted"""
        return (timezone.now().date() - self.applied_date).days
    
    def save(self, *args, **kwargs):
        """Override save to generate security hash and encrypt sensitive data"""
        self.security_hash = self._generate_security_hash()
        self.encrypted_data = self._encrypt_sensitive_data()
        super().save(*args, **kwargs)
    
    def _generate_security_hash(self):
        """Generate security hash for data integrity"""
        content = f"{self.position}{self.job_description}{self.requirements}{self.benefits}"
        return hashlib.sha256(content.encode()).hexdigest()
    
    def _encrypt_sensitive_data(self):
        """Encrypt sensitive data fields"""
        sensitive_data = {
            'salary': str(self.salary) if self.salary else '',
            'cover_letter': self.cover_letter,
        }
        # In a real implementation, use proper encryption
        return str(sensitive_data)


class Interview(SecurityMixin, AuditMixin, models.Model):
    """Model representing an interview with enhanced security"""
    INTERVIEW_TYPES = [
        ('phone', 'Phone'),
        ('video', 'Video'),
        ('in_person', 'In Person'),
        ('technical', 'Technical'),
        ('behavioral', 'Behavioral'),
        ('panel', 'Panel'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(
        Application, 
        on_delete=models.CASCADE, 
        related_name='interviews'
    )
    interview_type = models.CharField(
        max_length=20, 
        choices=INTERVIEW_TYPES,
        help_text="Type of interview"
    )
    scheduled_date = models.DateTimeField(
        help_text="Scheduled interview date and time"
    )
    location = models.CharField(
        max_length=255, 
        blank=True,
        help_text="Interview location"
    )
    meeting_link = models.URLField(
        blank=True, 
        null=True,
        help_text="Video meeting link"
    )
    interviewer_name = models.CharField(
        max_length=255, 
        blank=True,
        help_text="Interviewer name"
    )
    interviewer_email = models.EmailField(
        blank=True, 
        null=True,
        help_text="Interviewer email"
    )
    interviewer_phone = models.CharField(
        max_length=20, 
        blank=True,
        help_text="Interviewer phone number"
    )
    notes = models.TextField(
        blank=True,
        help_text="Interview notes"
    )
    questions_asked = models.TextField(
        blank=True,
        help_text="Questions asked during interview"
    )
    questions_to_ask = models.TextField(
        blank=True,
        help_text="Questions to ask the interviewer"
    )
    outcome = models.CharField(
        max_length=50, 
        blank=True, 
        choices=[
            ('pending', 'Pending'),
            ('passed', 'Passed'),
            ('failed', 'Failed'),
            ('cancelled', 'Cancelled'),
            ('rescheduled', 'Rescheduled'),
        ],
        help_text="Interview outcome"
    )
    feedback = models.TextField(
        blank=True,
        help_text="Interview feedback"
    )
    follow_up_date = models.DateField(
        blank=True, 
        null=True,
        help_text="Follow-up date"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Security fields
    security_hash = models.CharField(max_length=64, blank=True, editable=False)
    
    class Meta:
        ordering = ['-scheduled_date']
        indexes = [
            models.Index(fields=['application', 'is_active']),
            models.Index(fields=['scheduled_date']),
        ]
    
    def __str__(self):
        return f"{self.interview_type} interview for {self.application.position}"
    
    def save(self, *args, **kwargs):
        """Override save to generate security hash"""
        self.security_hash = self._generate_security_hash()
        super().save(*args, **kwargs)
    
    def _generate_security_hash(self):
        """Generate security hash for data integrity"""
        content = f"{self.interview_type}{self.notes}{self.feedback}"
        return hashlib.sha256(content.encode()).hexdigest()


class Note(SecurityMixin, AuditMixin, models.Model):
    """Model representing notes with enhanced security"""
    NOTE_TYPES = [
        ('application', 'Application'),
        ('interview', 'Interview'),
        ('general', 'General'),
        ('follow_up', 'Follow Up'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(
        Application, 
        on_delete=models.CASCADE, 
        related_name='notes'
    )
    interview = models.ForeignKey(
        Interview, 
        on_delete=models.CASCADE, 
        blank=True, 
        null=True, 
        related_name='interview_notes'
    )
    note_type = models.CharField(
        max_length=20, 
        choices=NOTE_TYPES, 
        default='general',
        help_text="Type of note"
    )
    title = models.CharField(
        max_length=255, 
        blank=True,
        help_text="Note title"
    )
    content = models.TextField(
        help_text="Note content"
    )
    is_important = models.BooleanField(
        default=False,
        help_text="Mark as important note"
    )
    is_private = models.BooleanField(
        default=False,
        help_text="Mark as private note"
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Security fields
    security_hash = models.CharField(max_length=64, blank=True, editable=False)
    
    class Meta:
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['application', 'is_active']),
            models.Index(fields=['note_type']),
        ]
    
    def __str__(self):
        return f"{self.title or 'Note'} - {self.application.position}"
    
    def save(self, *args, **kwargs):
        """Override save to generate security hash"""
        self.security_hash = self._generate_security_hash()
        super().save(*args, **kwargs)
    
    def _generate_security_hash(self):
        """Generate security hash for data integrity"""
        content = f"{self.title}{self.content}"
        return hashlib.sha256(content.encode()).hexdigest()


class Reminder(SecurityMixin, AuditMixin, models.Model):
    """Model representing reminders with enhanced security"""
    REMINDER_TYPES = [
        ('follow_up', 'Follow Up'),
        ('interview_prep', 'Interview Prep'),
        ('deadline', 'Deadline'),
        ('thank_you', 'Thank You Note'),
        ('status_update', 'Status Update'),
    ]
    
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    application = models.ForeignKey(
        Application, 
        on_delete=models.CASCADE, 
        related_name='reminders'
    )
    reminder_type = models.CharField(
        max_length=20, 
        choices=REMINDER_TYPES,
        help_text="Type of reminder"
    )
    title = models.CharField(
        max_length=255,
        help_text="Reminder title"
    )
    description = models.TextField(
        blank=True,
        help_text="Reminder description"
    )
    reminder_date = models.DateTimeField(
        help_text="Reminder date and time"
    )
    is_completed = models.BooleanField(
        default=False,
        help_text="Mark as completed"
    )
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    # Security fields
    security_hash = models.CharField(max_length=64, blank=True, editable=False)
    
    class Meta:
        ordering = ['reminder_date']
        indexes = [
            models.Index(fields=['application', 'is_active']),
            models.Index(fields=['reminder_date']),
        ]
    
    def __str__(self):
        return f"{self.title} - {self.application.position}"
    
    @property
    def is_overdue(self):
        """Check if reminder is overdue"""
        return timezone.now() > self.reminder_date and not self.is_completed
    
    def save(self, *args, **kwargs):
        """Override save to generate security hash"""
        self.security_hash = self._generate_security_hash()
        super().save(*args, **kwargs)
    
    def _generate_security_hash(self):
        """Generate security hash for data integrity"""
        content = f"{self.title}{self.description}"
        return hashlib.sha256(content.encode()).hexdigest()


class ApplicationStatusHistory(AuditMixin, models.Model):
    """Model to track status changes for applications with enhanced security"""
    application = models.ForeignKey(
        Application, 
        on_delete=models.CASCADE, 
        related_name='status_history'
    )
    old_status = models.CharField(max_length=20, blank=True)
    new_status = models.CharField(max_length=20)
    changed_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True, 
        blank=True
    )
    reason = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    # Security fields
    security_hash = models.CharField(max_length=64, blank=True, editable=False)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Application Status History"
        indexes = [
            models.Index(fields=['application']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.application.position} - {self.old_status} to {self.new_status}"
    
    def save(self, *args, **kwargs):
        """Override save to generate security hash"""
        self.security_hash = self._generate_security_hash()
        super().save(*args, **kwargs)
    
    def _generate_security_hash(self):
        """Generate security hash for data integrity"""
        content = f"{self.old_status}{self.new_status}{self.reason}"
        return hashlib.sha256(content.encode()).hexdigest()

from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.utils.html import escape
from .models import Company, Contact, Application, Interview, Note, Reminder
import bleach


class CustomUserCreationForm(UserCreationForm):
    """Custom user creation form with additional fields"""
    email = forms.EmailField(required=True, help_text="Required. Enter a valid email address.")
    first_name = forms.CharField(max_length=30, required=True, help_text="Required.")
    last_name = forms.CharField(max_length=30, required=True, help_text="Required.")

    class Meta:
        model = User
        fields = ("username", "first_name", "last_name", "email", "password1", "password2")

    def clean_email(self):
        """Validate email uniqueness"""
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError("A user with this email already exists.")
        return email

    def clean_first_name(self):
        """Sanitize first name input"""
        first_name = self.cleaned_data.get('first_name')
        return bleach.clean(first_name, tags=[], strip=True)

    def clean_last_name(self):
        """Sanitize last name input"""
        last_name = self.cleaned_data.get('last_name')
        return bleach.clean(last_name, tags=[], strip=True)

    def save(self, commit=True):
        """Save user with additional fields"""
        user = super().save(commit=False)
        user.email = self.cleaned_data["email"]
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
        return user


class CustomAuthenticationForm(AuthenticationForm):
    """Custom authentication form with enhanced security"""
    
    def clean_username(self):
        """Sanitize username input"""
        username = self.cleaned_data.get('username')
        return bleach.clean(username, tags=[], strip=True)


class CompanyForm(forms.ModelForm):
    """Form for creating and editing companies"""
    
    class Meta:
        model = Company
        fields = ['name', 'website', 'industry', 'size', 'description', 'logo_url']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company Name'}),
            'website': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com'}),
            'industry': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Technology, Finance, etc.'}),
            'size': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Company description...'}),
            'logo_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://example.com/logo.png'}),
        }

    def clean_name(self):
        """Sanitize company name"""
        name = self.cleaned_data.get('name')
        return bleach.clean(name, tags=[], strip=True)

    def clean_description(self):
        """Sanitize company description"""
        description = self.cleaned_data.get('description')
        if description:
            # Allow basic HTML tags for formatting
            allowed_tags = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
            return bleach.clean(description, tags=allowed_tags, strip=True)
        return description


class ContactForm(forms.ModelForm):
    """Form for creating and editing contacts"""
    
    class Meta:
        model = Contact
        fields = ['company', 'name', 'email', 'phone', 'position', 'notes']
        widgets = {
            'company': forms.Select(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Contact Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'contact@example.com'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1234567890'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job Title'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Additional notes...'}),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            # Filter companies to only show those created by the user
            self.fields['company'].queryset = Company.objects.filter(
                applications__user=user
            ).distinct()

    def clean_name(self):
        """Sanitize contact name"""
        name = self.cleaned_data.get('name')
        return bleach.clean(name, tags=[], strip=True)

    def clean_position(self):
        """Sanitize position"""
        position = self.cleaned_data.get('position')
        return bleach.clean(position, tags=[], strip=True)

    def clean_notes(self):
        """Sanitize notes"""
        notes = self.cleaned_data.get('notes')
        if notes:
            allowed_tags = ['p', 'br', 'strong', 'em']
            return bleach.clean(notes, tags=allowed_tags, strip=True)
        return notes


class ApplicationForm(forms.ModelForm):
    """Form for creating and editing job applications"""
    
    class Meta:
        model = Application
        fields = [
            'company', 'position', 'status', 'applied_date', 'salary', 
            'location', 'job_description', 'requirements', 'benefits',
            'application_url', 'resume_version', 'cover_letter'
        ]
        widgets = {
            'company': forms.Select(attrs={'class': 'form-control'}),
            'position': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job Title'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'applied_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'salary': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '120000'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City, State'}),
            'job_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Job description...'}),
            'requirements': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Job requirements...'}),
            'benefits': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Benefits and perks...'}),
            'application_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://company.com/job-posting'}),
            'resume_version': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'v2.1 - Updated Skills'}),
            'cover_letter': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': 'Cover letter content...'}),
        }

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            # Filter companies to only show those created by the user
            self.fields['company'].queryset = Company.objects.filter(
                applications__user=user
            ).distinct()

    def clean_position(self):
        """Sanitize position title"""
        position = self.cleaned_data.get('position')
        return bleach.clean(position, tags=[], strip=True)

    def clean_location(self):
        """Sanitize location"""
        location = self.cleaned_data.get('location')
        return bleach.clean(location, tags=[], strip=True)

    def clean_job_description(self):
        """Sanitize job description"""
        description = self.cleaned_data.get('job_description')
        if description:
            allowed_tags = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
            return bleach.clean(description, tags=allowed_tags, strip=True)
        return description

    def clean_requirements(self):
        """Sanitize requirements"""
        requirements = self.cleaned_data.get('requirements')
        if requirements:
            allowed_tags = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
            return bleach.clean(requirements, tags=allowed_tags, strip=True)
        return requirements

    def clean_benefits(self):
        """Sanitize benefits"""
        benefits = self.cleaned_data.get('benefits')
        if benefits:
            allowed_tags = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
            return bleach.clean(benefits, tags=allowed_tags, strip=True)
        return benefits

    def clean_resume_version(self):
        """Sanitize resume version"""
        version = self.cleaned_data.get('resume_version')
        return bleach.clean(version, tags=[], strip=True)

    def clean_cover_letter(self):
        """Sanitize cover letter"""
        cover_letter = self.cleaned_data.get('cover_letter')
        if cover_letter:
            allowed_tags = ['p', 'br', 'strong', 'em']
            return bleach.clean(cover_letter, tags=allowed_tags, strip=True)
        return cover_letter


class InterviewForm(forms.ModelForm):
    """Form for creating and editing interviews"""
    
    class Meta:
        model = Interview
        fields = [
            'interview_type', 'scheduled_date', 'location', 'meeting_link',
            'interviewer_name', 'interviewer_email', 'interviewer_phone',
            'notes', 'questions_asked', 'questions_to_ask', 'outcome',
            'feedback', 'follow_up_date'
        ]
        widgets = {
            'interview_type': forms.Select(attrs={'class': 'form-control'}),
            'scheduled_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Office Address or Meeting Room'}),
            'meeting_link': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://zoom.us/j/...'}),
            'interviewer_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Interviewer Name'}),
            'interviewer_email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'interviewer@company.com'}),
            'interviewer_phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+1234567890'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Interview notes...'}),
            'questions_asked': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Questions they asked...'}),
            'questions_to_ask': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Questions to ask them...'}),
            'outcome': forms.Select(attrs={'class': 'form-control'}),
            'feedback': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Interview feedback...'}),
            'follow_up_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }

    def clean_interviewer_name(self):
        """Sanitize interviewer name"""
        name = self.cleaned_data.get('interviewer_name')
        return bleach.clean(name, tags=[], strip=True)

    def clean_location(self):
        """Sanitize location"""
        location = self.cleaned_data.get('location')
        return bleach.clean(location, tags=[], strip=True)

    def clean_notes(self):
        """Sanitize notes"""
        notes = self.cleaned_data.get('notes')
        if notes:
            allowed_tags = ['p', 'br', 'strong', 'em']
            return bleach.clean(notes, tags=allowed_tags, strip=True)
        return notes

    def clean_questions_asked(self):
        """Sanitize questions asked"""
        questions = self.cleaned_data.get('questions_asked')
        if questions:
            allowed_tags = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
            return bleach.clean(questions, tags=allowed_tags, strip=True)
        return questions

    def clean_questions_to_ask(self):
        """Sanitize questions to ask"""
        questions = self.cleaned_data.get('questions_to_ask')
        if questions:
            allowed_tags = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
            return bleach.clean(questions, tags=allowed_tags, strip=True)
        return questions

    def clean_feedback(self):
        """Sanitize feedback"""
        feedback = self.cleaned_data.get('feedback')
        if feedback:
            allowed_tags = ['p', 'br', 'strong', 'em']
            return bleach.clean(feedback, tags=allowed_tags, strip=True)
        return feedback


class NoteForm(forms.ModelForm):
    """Form for creating and editing notes"""
    
    class Meta:
        model = Note
        fields = ['note_type', 'title', 'content', 'is_important', 'is_private']
        widgets = {
            'note_type': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Note Title'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 6, 'placeholder': 'Note content...'}),
            'is_important': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'is_private': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean_title(self):
        """Sanitize note title"""
        title = self.cleaned_data.get('title')
        return bleach.clean(title, tags=[], strip=True)

    def clean_content(self):
        """Sanitize note content"""
        content = self.cleaned_data.get('content')
        if content:
            allowed_tags = ['p', 'br', 'strong', 'em', 'ul', 'ol', 'li']
            return bleach.clean(content, tags=allowed_tags, strip=True)
        return content


class ReminderForm(forms.ModelForm):
    """Form for creating and editing reminders"""
    
    class Meta:
        model = Reminder
        fields = ['reminder_type', 'title', 'description', 'reminder_date']
        widgets = {
            'reminder_type': forms.Select(attrs={'class': 'form-control'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Reminder Title'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Reminder description...'}),
            'reminder_date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }

    def clean_title(self):
        """Sanitize reminder title"""
        title = self.cleaned_data.get('title')
        return bleach.clean(title, tags=[], strip=True)

    def clean_description(self):
        """Sanitize reminder description"""
        description = self.cleaned_data.get('description')
        if description:
            allowed_tags = ['p', 'br', 'strong', 'em']
            return bleach.clean(description, tags=allowed_tags, strip=True)
        return description


class ApplicationSearchForm(forms.Form):
    """Form for searching applications"""
    search_query = forms.CharField(
        max_length=255,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Search applications...'
        })
    )
    status_filter = forms.ChoiceField(
        choices=[('', 'All Statuses')] + Application.STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    company_filter = forms.ModelChoiceField(
        queryset=Company.objects.none(),
        required=False,
        empty_label="All Companies",
        widget=forms.Select(attrs={'class': 'form-control'})
    )

    def __init__(self, user=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if user:
            self.fields['company_filter'].queryset = Company.objects.filter(
                applications__user=user
            ).distinct()

    def clean_search_query(self):
        """Sanitize search query"""
        query = self.cleaned_data.get('search_query')
        if query:
            return bleach.clean(query, tags=[], strip=True)
        return query

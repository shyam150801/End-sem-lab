from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login, logout
from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.contrib.auth.models import User
import csv
import json

from .models import Company, Contact, Application, Interview, Note, Reminder, ApplicationStatusHistory
from .forms import (
    CustomUserCreationForm, CustomAuthenticationForm, CompanyForm, 
    ContactForm, ApplicationForm, InterviewForm, NoteForm, 
    ReminderForm, ApplicationSearchForm
)


def home(request):
    """Home page view"""
    if request.user.is_authenticated:
        return redirect('applications:dashboard')
    return render(request, 'applications/home.html')


def register_view(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, '🎉 Congratulations! Your account has been created successfully! Welcome to Job Application Tracker!')
            return redirect('applications:dashboard')
    else:
        form = CustomUserCreationForm()
    return render(request, 'applications/register.html', {'form': form})


def login_view(request):
    """User login view"""
    if request.method == 'POST':
        form = CustomAuthenticationForm(data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('applications:dashboard')
    else:
        form = CustomAuthenticationForm()
    return render(request, 'applications/login.html', {'form': form})


def logout_view(request):
    """User logout view"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('applications:home')


@login_required
def dashboard(request):
    """Dashboard view showing user's application statistics"""
    user = request.user
    
    # Get application statistics
    total_applications = Application.objects.filter(user=user, is_active=True).count()
    active_applications = Application.objects.filter(
        user=user, 
        is_active=True,
        status__in=['applied', 'under_review', 'interview_scheduled', 'interviewed']
    ).count()
    
    # Get recent applications
    recent_applications = Application.objects.filter(
        user=user, 
        is_active=True
    ).order_by('-applied_date')[:5]
    
    # Get upcoming interviews
    upcoming_interviews = Interview.objects.filter(
        application__user=user,
        scheduled_date__gte=timezone.now(),
        is_active=True
    ).order_by('scheduled_date')[:5]
    
    # Get overdue reminders
    overdue_reminders = Reminder.objects.filter(
        application__user=user,
        reminder_date__lt=timezone.now(),
        is_completed=False,
        is_active=True
    ).order_by('reminder_date')[:5]
    
    # Get status distribution
    status_counts = {}
    for status, _ in Application.STATUS_CHOICES:
        count = Application.objects.filter(user=user, status=status, is_active=True).count()
        if count > 0:
            status_counts[status] = count
    
    context = {
        'total_applications': total_applications,
        'active_applications': active_applications,
        'recent_applications': recent_applications,
        'upcoming_interviews': upcoming_interviews,
        'overdue_reminders': overdue_reminders,
        'status_counts': status_counts,
    }
    
    return render(request, 'applications/dashboard.html', context)


@login_required
def application_list(request):
    """List all applications for the logged-in user"""
    user = request.user
    applications = Application.objects.filter(user=user, is_active=True)
    
    # Handle search and filtering
    search_form = ApplicationSearchForm(user=user, data=request.GET)
    if search_form.is_valid():
        search_query = search_form.cleaned_data.get('search_query')
        status_filter = search_form.cleaned_data.get('status_filter')
        company_filter = search_form.cleaned_data.get('company_filter')
        
        if search_query:
            applications = applications.filter(
                Q(position__icontains=search_query) |
                Q(company__name__icontains=search_query) |
                Q(location__icontains=search_query)
            )
        
        if status_filter:
            applications = applications.filter(status=status_filter)
        
        if company_filter:
            applications = applications.filter(company=company_filter)
    
    # Pagination
    paginator = Paginator(applications, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'search_form': search_form,
    }
    
    return render(request, 'applications/application_list.html', context)


@login_required
def application_detail(request, pk):
    """Detail view for a specific application"""
    application = get_object_or_404(Application, pk=pk, user=request.user)
    
    # Get related data
    interviews = application.interviews.filter(is_active=True).order_by('-scheduled_date')
    notes = application.notes.filter(is_active=True).order_by('-created_at')
    reminders = application.reminders.filter(is_active=True).order_by('reminder_date')
    status_history = application.status_history.all()[:10]
    
    context = {
        'application': application,
        'interviews': interviews,
        'notes': notes,
        'reminders': reminders,
        'status_history': status_history,
    }
    
    return render(request, 'applications/application_detail.html', context)


@login_required
def application_create(request):
    """Create a new application"""
    if request.method == 'POST':
        form = ApplicationForm(user=request.user, data=request.POST)
        if form.is_valid():
            application = form.save(commit=False)
            application.user = request.user
            application.save()
            
            # Create status history entry
            ApplicationStatusHistory.objects.create(
                application=application,
                new_status=application.status,
                changed_by=request.user,
                reason="Application created"
            )
            
            messages.success(request, 'Application created successfully!')
            return redirect('applications:application_detail', pk=application.pk)
    else:
        form = ApplicationForm(user=request.user)
    
    return render(request, 'applications/application_form.html', {
        'form': form,
        'title': 'Create New Application'
    })


@login_required
def application_edit(request, pk):
    """Edit an existing application"""
    application = get_object_or_404(Application, pk=pk, user=request.user)
    
    if request.method == 'POST':
        form = ApplicationForm(user=request.user, data=request.POST, instance=application)
        if form.is_valid():
            old_status = application.status
            application = form.save()
            
            # Create status history entry if status changed
            if old_status != application.status:
                ApplicationStatusHistory.objects.create(
                    application=application,
                    old_status=old_status,
                    new_status=application.status,
                    changed_by=request.user,
                    reason="Status updated"
                )
            
            messages.success(request, 'Application updated successfully!')
            return redirect('applications:application_detail', pk=application.pk)
    else:
        form = ApplicationForm(user=request.user, instance=application)
    
    return render(request, 'applications/application_form.html', {
        'form': form,
        'title': 'Edit Application',
        'application': application
    })


@login_required
@require_http_methods(["POST"])
def application_delete(request, pk):
    """Delete an application"""
    application = get_object_or_404(Application, pk=pk, user=request.user)
    application.is_active = False
    application.save()
    messages.success(request, 'Application deleted successfully!')
    return redirect('applications:application_list')


@login_required
def company_list(request):
    """List all companies"""
    companies = Company.objects.filter(is_active=True).order_by('name')
    
    # Pagination
    paginator = Paginator(companies, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'applications/company_list.html', {'page_obj': page_obj})


@login_required
def company_create(request):
    """Create a new company"""
    if request.method == 'POST':
        form = CompanyForm(data=request.POST)
        if form.is_valid():
            company = form.save()
            messages.success(request, 'Company created successfully!')
            return redirect('applications:company_list')
    else:
        form = CompanyForm()
    
    return render(request, 'applications/company_form.html', {
        'form': form,
        'title': 'Create New Company'
    })


@login_required
def interview_create(request, application_pk):
    """Create a new interview for an application"""
    application = get_object_or_404(Application, pk=application_pk, user=request.user)
    
    if request.method == 'POST':
        form = InterviewForm(data=request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.application = application
            interview.save()
            messages.success(request, 'Interview scheduled successfully!')
            return redirect('applications:application_detail', pk=application.pk)
    else:
        form = InterviewForm()
    
    return render(request, 'applications/interview_form.html', {
        'form': form,
        'title': 'Schedule Interview',
        'application': application
    })


@login_required
def note_create(request, application_pk):
    """Create a new note for an application"""
    application = get_object_or_404(Application, pk=application_pk, user=request.user)
    
    if request.method == 'POST':
        form = NoteForm(data=request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.application = application
            note.save()
            messages.success(request, 'Note added successfully!')
            return redirect('applications:application_detail', pk=application.pk)
    else:
        form = NoteForm()
    
    return render(request, 'applications/note_form.html', {
        'form': form,
        'title': 'Add Note',
        'application': application
    })


@login_required
def reminder_create(request, application_pk):
    """Create a new reminder for an application"""
    application = get_object_or_404(Application, pk=application_pk, user=request.user)
    
    if request.method == 'POST':
        form = ReminderForm(data=request.POST)
        if form.is_valid():
            reminder = form.save(commit=False)
            reminder.application = application
            reminder.save()
            messages.success(request, 'Reminder created successfully!')
            return redirect('applications:application_detail', pk=application.pk)
    else:
        form = ReminderForm()
    
    return render(request, 'applications/reminder_form.html', {
        'form': form,
        'title': 'Create Reminder',
        'application': application
    })


@login_required
def export_applications(request):
    """Export applications to CSV"""
    user = request.user
    applications = Application.objects.filter(user=user, is_active=True)
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="job_applications.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Company', 'Position', 'Status', 'Applied Date', 'Salary', 
        'Location', 'Job Description', 'Requirements', 'Benefits'
    ])
    
    for app in applications:
        writer.writerow([
            app.company.name,
            app.position,
            app.get_status_display(),
            app.applied_date,
            app.salary or '',
            app.location or '',
            app.job_description or '',
            app.requirements or '',
            app.benefits or ''
        ])
    
    return response


@login_required
def api_application_stats(request):
    """API endpoint for application statistics"""
    user = request.user
    
    stats = {
        'total_applications': Application.objects.filter(user=user, is_active=True).count(),
        'active_applications': Application.objects.filter(
            user=user, 
            is_active=True,
            status__in=['applied', 'under_review', 'interview_scheduled', 'interviewed']
        ).count(),
        'interviews_scheduled': Interview.objects.filter(
            application__user=user,
            scheduled_date__gte=timezone.now(),
            is_active=True
        ).count(),
        'overdue_reminders': Reminder.objects.filter(
            application__user=user,
            reminder_date__lt=timezone.now(),
            is_completed=False,
            is_active=True
        ).count(),
    }
    
    return JsonResponse(stats)


@login_required
@csrf_protect
def update_application_status(request, pk):
    """Update application status via AJAX"""
    if request.method == 'POST':
        application = get_object_or_404(Application, pk=pk, user=request.user)
        new_status = request.POST.get('status')
        
        if new_status in dict(Application.STATUS_CHOICES):
            old_status = application.status
            application.status = new_status
            application.save()
            
            # Create status history entry
            ApplicationStatusHistory.objects.create(
                application=application,
                old_status=old_status,
                new_status=new_status,
                changed_by=request.user,
                reason="Status updated via dashboard"
            )
            
            return JsonResponse({'success': True, 'new_status': new_status})
    
    return JsonResponse({'success': False, 'error': 'Invalid request'})
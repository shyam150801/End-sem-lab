from django.urls import path
from . import views

app_name = 'applications'

urlpatterns = [
    # Authentication URLs
    path('', views.home, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Application URLs
    path('applications/', views.application_list, name='application_list'),
    path('applications/create/', views.application_create, name='application_create'),
    path('applications/<uuid:pk>/', views.application_detail, name='application_detail'),
    path('applications/<uuid:pk>/edit/', views.application_edit, name='application_edit'),
    path('applications/<uuid:pk>/delete/', views.application_delete, name='application_delete'),
    path('applications/<uuid:pk>/update-status/', views.update_application_status, name='update_application_status'),
    
    # Company URLs
    path('companies/', views.company_list, name='company_list'),
    path('companies/create/', views.company_create, name='company_create'),
    
    # Interview URLs
    path('applications/<uuid:application_pk>/interviews/create/', views.interview_create, name='interview_create'),
    
    # Note URLs
    path('applications/<uuid:application_pk>/notes/create/', views.note_create, name='note_create'),
    
    # Reminder URLs
    path('applications/<uuid:application_pk>/reminders/create/', views.reminder_create, name='reminder_create'),
    
    # Export URLs
    path('export/', views.export_applications, name='export_applications'),
    
    # API URLs
    path('api/stats/', views.api_application_stats, name='api_application_stats'),
]

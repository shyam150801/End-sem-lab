# Job Application Tracker

A comprehensive, secure web application for managing job applications with a focus on data privacy and input sanitization.

## 🚀 Features

- **Application Management**: Create, edit, and track job applications
- **Company Database**: Maintain company and contact information
- **Interview Scheduling**: Schedule and manage interviews with notes
- **Progress Tracking**: Monitor application status and statistics
- **Note Taking**: Add notes and reminders to applications
- **Data Export**: Export application data to CSV format
- **Security First**: Comprehensive security measures throughout
- **Responsive Design**: Mobile-friendly interface

## 🛡️ Security Features

- **Input Sanitization**: All user inputs are validated and sanitized
- **CSRF Protection**: Cross-site request forgery protection
- **XSS Prevention**: Cross-site scripting protection
- **SQL Injection Prevention**: Parameterized queries and ORM usage
- **Secure Authentication**: bcrypt password hashing
- **Session Security**: Secure session management
- **Data Encryption**: Sensitive data encryption
- **Audit Logging**: Comprehensive audit trail
- **Rate Limiting**: Protection against abuse
- **Security Headers**: Comprehensive security headers

## 🏗️ Architecture

### Technology Stack
- **Backend**: Django 5.2.7 (Python web framework)
- **Database**: SQLite (development) / PostgreSQL (production)
- **Frontend**: Bootstrap 5.3, HTML5, CSS3, JavaScript
- **Security**: Bleach, bcrypt, Django security middleware
- **Deployment**: Docker containers with Kubernetes orchestration

### System Components
- **Models**: User, Company, Application, Interview, Note, Reminder
- **Views**: CRUD operations with security validation
- **Forms**: Secure form handling with input sanitization
- **Templates**: Responsive Bootstrap-based UI
- **Middleware**: Security, audit, and data integrity middleware
- **Tests**: Comprehensive test suite covering security and functionality

## 📋 Prerequisites

- Python 3.11+
- Django 5.2.7
- SQLite (development) or PostgreSQL (production)
- Docker (for containerized deployment)
- Kubernetes (for orchestrated deployment)

## 🚀 Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd job_tracker
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

4. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

5. **Run development server**
   ```bash
   python manage.py runserver
   ```

6. **Access the application**
   - Web: http://localhost:8000
   - Admin: http://localhost:8000/admin

### Docker Deployment

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Access the application**
   - Web: http://localhost:8000
   - Admin: http://localhost:8000/admin

### Kubernetes Deployment

1. **Create namespace**
   ```bash
   kubectl create namespace job-tracker
   ```

2. **Apply configurations**
   ```bash
   kubectl apply -f k8s/
   ```

3. **Verify deployment**
   ```bash
   kubectl get pods -n job-tracker
   ```

## 🧪 Testing

### Run Tests
```bash
# Run all tests
python manage.py test

# Run specific test categories
python manage.py test applications.tests.SecurityTestCase
python manage.py test applications.tests.AuthenticationTestCase
python manage.py test applications.tests.ApplicationTestCase

# Run with coverage
coverage run --source='.' manage.py test
coverage report
coverage html
```

### Test Categories
- **Security Tests**: SQL injection, XSS, CSRF protection
- **Authentication Tests**: User registration, login, logout
- **Functional Tests**: CRUD operations, data validation
- **Integration Tests**: API endpoints, database operations

## 📚 Documentation

- [Software Requirements Specification](SRS.md)
- [Agile Planning Document](Agile_Planning.md)
- [System Architecture](System_Architecture.md)
- [Threat Analysis](Threat_Analysis.md)
- [Attack Trees](Attack_Trees.md)
- [Test Cases](Test_Cases.md)
- [Final Documentation](Final_Documentation.md)

## 🔧 Configuration

### Environment Variables
```bash
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=yourdomain.com,localhost
DATABASE_URL=postgresql://user:password@host:port/dbname
CSRF_TRUSTED_ORIGINS=https://yourdomain.com
```

### Security Settings
```python
SECURE_BROWSER_XSS_FILTER = True
SECURE_CONTENT_TYPE_NOSNIFF = True
X_FRAME_OPTIONS = 'DENY'
SECURE_HSTS_SECONDS = 31536000
```

## 📊 Project Structure

```
job_tracker/
├── applications/           # Main Django app
│   ├── models.py          # Database models
│   ├── views.py           # View functions
│   ├── forms.py           # Form classes
│   ├── urls.py            # URL patterns
│   ├── security.py        # Security middleware
│   ├── tests.py           # Test cases
│   └── templates/         # HTML templates
├── job_tracker/           # Django project settings
│   ├── settings.py        # Configuration
│   ├── urls.py           # Main URL config
│   └── wsgi.py           # WSGI config
├── k8s/                   # Kubernetes manifests
├── static/                # Static files
├── Dockerfile            # Docker configuration
├── docker-compose.yml    # Docker Compose config
├── requirements.txt      # Python dependencies
└── manage.py             # Django management script
```

## 🔒 Security Implementation

### Input Validation
- Server-side validation for all inputs
- HTML sanitization using Bleach
- SQL injection prevention via Django ORM
- XSS protection with output encoding

### Authentication
- Secure password hashing with bcrypt
- Session management with secure cookies
- CSRF protection on all forms
- User authentication with Django's built-in system

### Data Protection
- Data encryption at rest and in transit
- PII data masking in logs
- Secure data storage with integrity checks
- Comprehensive audit logging

## 🚀 Deployment

### Production Deployment
1. Set up PostgreSQL database
2. Configure environment variables
3. Run database migrations
4. Collect static files
5. Deploy with Docker/Kubernetes
6. Configure SSL certificates
7. Set up monitoring and logging

### Monitoring
- Application performance monitoring
- Security event logging
- Database performance tracking
- User activity auditing

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Write comprehensive tests
- Include security considerations
- Update documentation as needed

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support, email support@jobtracker.com or join our Slack channel.

## 🙏 Acknowledgments

- Django community for the excellent framework
- Bootstrap team for the responsive UI components
- Security researchers for best practices guidance

---

**Built with ❤️ by the Development Team**

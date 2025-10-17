# System Architecture & Database Design
## Job Application Tracker - Draw.io Diagrams

### 1. System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER                             │
├─────────────────────────────────────────────────────────────────┤
│  Web Browser (Chrome, Firefox, Safari, Edge)                    │
│  ├── HTML5/CSS3/JavaScript                                     │
│  ├── Bootstrap Framework                                       │
│  └── AJAX for API calls                                        │
└─────────────────────────────────────────────────────────────────┘
                                │
                                │ HTTPS/TLS
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                           │
├─────────────────────────────────────────────────────────────────┤
│  Django Templates                                              │
│  ├── Base Template                                             │
│  ├── Authentication Templates                                  │
│  ├── Application Management Templates                          │
│  └── Dashboard Templates                                       │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                     APPLICATION LAYER                           │
├─────────────────────────────────────────────────────────────────┤
│  Django Application Server                                     │
│  ├── URL Routing                                               │
│  ├── View Controllers                                          │
│  ├── Business Logic                                            │
│  ├── Form Validation                                           │
│  └── Security Middleware                                       │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                      DATA LAYER                                 │
├─────────────────────────────────────────────────────────────────┤
│  Django ORM                                                    │
│  ├── Model Definitions                                         │
│  ├── Database Migrations                                       │
│  └── Query Optimization                                        │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    DATABASE LAYER                               │
├─────────────────────────────────────────────────────────────────┤
│  SQLite Database                                               │
│  ├── Users Table                                               │
│  ├── Companies Table                                           │
│  ├── Contacts Table                                            │
│  ├── Applications Table                                        │
│  ├── Interviews Table                                          │
│  └── Notes Table                                               │
└─────────────────────────────────────────────────────────────────┘
```

### 2. Database Schema Design

#### Entity Relationship Diagram (ERD)

```
┌─────────────┐    1:N    ┌─────────────┐    1:N    ┌─────────────┐
│    Users    │───────────│ Applications│───────────│  Companies  │
├─────────────┤           ├─────────────┤           ├─────────────┤
│ id (PK)     │           │ id (PK)     │           │ id (PK)     │
│ username    │           │ user_id (FK)│           │ name        │
│ email       │           │ company_id  │           │ website     │
│ password    │           │ position    │           │ industry    │
│ first_name  │           │ status      │           │ size        │
│ last_name   │           │ applied_date│           │ description │
│ created_at  │           │ salary      │           │ created_at  │
│ updated_at  │           │ location    │           │ updated_at  │
│ is_active   │           │ created_at  │           │ is_active   │
└─────────────┘           │ updated_at  │           └─────────────┘
                          └─────────────┘
                                   │
                                   │ 1:N
                                   ▼
                          ┌─────────────┐
                          │  Contacts   │
                          ├─────────────┤
                          │ id (PK)     │
                          │ company_id  │
                          │ name        │
                          │ email       │
                          │ phone       │
                          │ position    │
                          │ created_at  │
                          │ updated_at  │
                          └─────────────┘

┌─────────────┐    1:N    ┌─────────────┐
│Applications│───────────│  Interviews │
├─────────────┤           ├─────────────┤
│ id (PK)     │           │ id (PK)     │
│ ...         │           │ app_id (FK) │
└─────────────┘           │ date_time   │
                          │ type        │
                          │ location    │
                          │ notes       │
                          │ outcome     │
                          │ created_at  │
                          │ updated_at  │
                          └─────────────┘

┌─────────────┐    1:N    ┌─────────────┐
│Applications│───────────│    Notes    │
├─────────────┤           ├─────────────┤
│ id (PK)     │           │ id (PK)     │
│ ...         │           │ app_id (FK) │
└─────────────┘           │ content     │
                          │ note_type   │
                          │ created_at  │
                          │ updated_at  │
                          └─────────────┘
```

### 3. Security Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    SECURITY LAYERS                              │
├─────────────────────────────────────────────────────────────────┤
│  Layer 1: Network Security                                      │
│  ├── HTTPS/TLS Encryption                                       │
│  ├── Firewall Rules                                             │
│  └── DDoS Protection                                            │
├─────────────────────────────────────────────────────────────────┤
│  Layer 2: Application Security                                  │
│  ├── CSRF Protection                                            │
│  ├── XSS Prevention                                             │
│  ├── SQL Injection Prevention                                   │
│  ├── Input Validation & Sanitization                            │
│  └── Session Management                                         │
├─────────────────────────────────────────────────────────────────┤
│  Layer 3: Authentication & Authorization                        │
│  ├── Password Hashing (bcrypt)                                  │
│  ├── JWT Tokens                                                 │
│  ├── Role-Based Access Control                                  │
│  └── Multi-Factor Authentication                                │
├─────────────────────────────────────────────────────────────────┤
│  Layer 4: Data Security                                         │
│  ├── Data Encryption at Rest                                    │
│  ├── Data Encryption in Transit                                 │
│  ├── PII Data Masking                                           │
│  └── Audit Logging                                              │
└─────────────────────────────────────────────────────────────────┘
```

### 4. Deployment Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    KUBERNETES CLUSTER                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Node 1        │  │   Node 2        │  │   Node 3        │ │
│  │                 │  │                 │  │                 │ │
│  │ ┌─────────────┐ │  │ ┌─────────────┐ │  │ ┌─────────────┐ │ │
│  │ │   Pod 1     │ │  │ │   Pod 2     │ │  │ │   Pod 3     │ │ │
│  │ │ Django App  │ │  │ │ Django App  │ │  │ │ Django App  │ │ │
│  │ └─────────────┘ │  │ └─────────────┘ │  │ └─────────────┘ │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Service       │  │   ConfigMap     │  │   Secret        │ │
│  │   Load Balancer │  │   Configuration │  │   API Keys      │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Ingress       │  │   Persistent    │  │   Monitoring    │ │
│  │   Controller    │  │   Volume        │  │   & Logging     │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────┐
│                    EXTERNAL SERVICES                            │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   DNS Service   │  │   SSL/TLS       │  │   Backup        │ │
│  │   (Cloudflare)  │  │   Certificates  │  │   Storage       │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### 5. Data Flow Diagram

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│    User     │───▶│   Browser   │───▶│   Django    │───▶│  Database   │
│             │    │             │    │   Server    │    │             │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Input     │    │   HTTPS     │    │ Validation  │    │   SQLite    │
│ Validation  │    │ Encryption  │    │ & Sanitize  │    │   Storage   │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
       │                   │                   │                   │
       │                   │                   │                   │
       ▼                   ▼                   ▼                   ▼
┌─────────────┐    ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   CSRF      │    │   Session   │    │   Audit     │    │   Backup    │
│ Protection  │    │ Management  │    │   Logging   │    │   & Sync    │
└─────────────┘    └─────────────┘    └─────────────┘    └─────────────┘
```

### 6. Component Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    DJANGO APPLICATION                           │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Models        │  │   Views         │  │   Templates     │ │
│  │                 │  │                 │  │                 │ │
│  │ • User          │  │ • Auth Views    │  │ • Base Template │ │
│  │ • Company       │  │ • App Views     │  │ • Login/Register│ │
│  │ • Application   │  │ • API Views     │  │ • Dashboard     │ │
│  │ • Interview     │  │ • Admin Views   │  │ • Forms         │ │
│  │ • Note          │  │                 │  │                 │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
├─────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐ │
│  │   Forms         │  │   Middleware     │  │   Utils         │ │
│  │                 │  │                 │  │                 │ │
│  │ • UserForm      │  │ • Security      │  │ • Validators    │ │
│  │ • AppForm       │  │ • CSRF          │  │ • Helpers       │ │
│  │ • CompanyForm   │  │ • Session       │  │ • Decorators    │ │
│  │ • InterviewForm │  │ • Auth          │  │ • Signals       │ │
│  └─────────────────┘  └─────────────────┘  └─────────────────┘ │
└─────────────────────────────────────────────────────────────────┘
```

### 7. Security Controls Matrix

| Control Type | Implementation | Location | Purpose |
|--------------|----------------|----------|---------|
| **Authentication** | Django Auth | Views | User identity verification |
| **Authorization** | Permission System | Models | Access control |
| **Input Validation** | Django Forms | Forms | Data sanitization |
| **CSRF Protection** | Django Middleware | Middleware | Cross-site request forgery |
| **XSS Prevention** | Template Escaping | Templates | Cross-site scripting |
| **SQL Injection** | Django ORM | Models | Database security |
| **Session Security** | Secure Cookies | Settings | Session management |
| **Password Security** | bcrypt Hashing | User Model | Password protection |
| **Data Encryption** | Field Encryption | Models | Sensitive data protection |
| **Audit Logging** | Custom Logging | Utils | Security monitoring |

### 8. Database Table Specifications

#### Users Table
```sql
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username VARCHAR(150) UNIQUE NOT NULL,
    email VARCHAR(254) UNIQUE NOT NULL,
    password VARCHAR(128) NOT NULL,
    first_name VARCHAR(150),
    last_name VARCHAR(150),
    is_active BOOLEAN DEFAULT TRUE,
    is_staff BOOLEAN DEFAULT FALSE,
    is_superuser BOOLEAN DEFAULT FALSE,
    date_joined DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_login DATETIME,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### Companies Table
```sql
CREATE TABLE companies (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR(255) NOT NULL,
    website VARCHAR(255),
    industry VARCHAR(100),
    size VARCHAR(50),
    description TEXT,
    logo_url VARCHAR(500),
    is_active BOOLEAN DEFAULT TRUE,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

#### Applications Table
```sql
CREATE TABLE applications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    company_id INTEGER NOT NULL,
    position VARCHAR(255) NOT NULL,
    status VARCHAR(50) DEFAULT 'Applied',
    applied_date DATE NOT NULL,
    salary DECIMAL(10,2),
    location VARCHAR(255),
    job_description TEXT,
    requirements TEXT,
    benefits TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (company_id) REFERENCES companies(id)
);
```

### 9. API Endpoints Design

```
Authentication Endpoints:
POST /api/auth/register/          - User registration
POST /api/auth/login/             - User login
POST /api/auth/logout/            - User logout
POST /api/auth/password-reset/    - Password reset

Application Endpoints:
GET    /api/applications/         - List applications
POST   /api/applications/         - Create application
GET    /api/applications/{id}/    - Get application
PUT    /api/applications/{id}/    - Update application
DELETE /api/applications/{id}/    - Delete application

Company Endpoints:
GET    /api/companies/            - List companies
POST   /api/companies/            - Create company
GET    /api/companies/{id}/       - Get company
PUT    /api/companies/{id}/       - Update company
DELETE /api/companies/{id}/       - Delete company

Interview Endpoints:
GET    /api/interviews/           - List interviews
POST   /api/interviews/           - Create interview
GET    /api/interviews/{id}/      - Get interview
PUT    /api/interviews/{id}/      - Update interview
DELETE /api/interviews/{id}/      - Delete interview
```

### 10. Draw.io Import Instructions

To import these diagrams into Draw.io:

1. **System Architecture**: Copy the ASCII art and paste into Draw.io text shapes
2. **Database Schema**: Use Draw.io's Entity Relationship diagram template
3. **Security Architecture**: Create layered rectangles with text labels
4. **Deployment Architecture**: Use Kubernetes shapes from Draw.io library
5. **Data Flow**: Use flowchart shapes and arrows
6. **Component Diagram**: Use rectangle shapes with text labels

**Recommended Draw.io Templates**:
- System Architecture: AWS Architecture template
- Database Design: Entity Relationship template
- Security: Security Architecture template
- Deployment: Kubernetes template
- Data Flow: Flowchart template

---

**Document Version**: 1.0  
**Last Updated**: [Current Date]  
**Prepared By**: System Architect  
**Approved By**: Technical Lead

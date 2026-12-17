<div align="center">

### Placement & Recruitment Management Platform

*Connecting the right talent with the right opportunities*

[![Flask](https://img.shields.io/badge/Flask-3.0-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Vue.js](https://img.shields.io/badge/Vue.js-3.5-4FC08D?style=for-the-badge&logo=vue.js&logoColor=white)](https://vuejs.org/)
[![Vite](https://img.shields.io/badge/Vite-8.1-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)
[![Bootstrap](https://img.shields.io/badge/Bootstrap-5.3-7952B3?style=for-the-badge&logo=bootstrap&logoColor=white)](https://getbootstrap.com/)
[![SQLite](https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://sqlite.org/)
[![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)
[![Celery](https://img.shields.io/badge/Celery-37814A?style=for-the-badge&logo=celery&logoColor=white)](https://docs.celeryq.dev/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)

---

**TalentHive** connects students, recruiters, and placement administrators through a unified recruitment platform — from company approval and job-drive creation to applications, shortlisting, automated notifications, placement reporting, and asynchronous data exports.

[Overview](#-overview) •
[Features](#-core-features) •
[Installation](#-installation) •
[API Reference](#-api-overview) •

</div>

---

## 📋 Overview

TalentHive is a full-stack placement and recruitment management system designed for educational institutions. It digitizes the entire campus placement lifecycle — from company onboarding and job-drive publishing to student applications, interview scheduling, and placement analytics.

The platform serves **three distinct user roles**, each with a dedicated portal:

| Role | Portal | Key Capabilities |
|------|--------|-------------------|
| 🛡️ **Admin** | Placement Office Dashboard | Approve companies & drives, manage blacklists, oversee all applications, search across entities |
| 🏢 **Company / Recruiter** | Company Portal | Create placement drives, review applicants, shortlist & schedule interviews, export CSV reports |
| 🎓 **Student** | Student Portal | Browse approved drives, apply with CGPA gating, track application status, view interviews, export history |

---

## 💡 Why TalentHive?

Campus placement processes at most universities are fragmented — spreadsheets for tracking, email chains for coordination, and no centralized visibility. TalentHive solves this by providing:

- **Single source of truth** — One platform for every stakeholder in the placement process
- **Role-based access control** — Each user sees only what's relevant to their role
- **Automated background jobs** — Monthly reports, interview reminders, and CSV exports run asynchronously via Celery
- **Real-time notifications** — Students get in-app status updates; companies receive HTML email reports
- **Google Chat integration** — Interview reminders delivered directly to Google Chat via webhooks
- **Zero-friction onboarding** — Students and companies self-register; admins approve with a single click

---

## ✨ Core Features

### 🛡️ Admin Portal

- **Dashboard** with aggregate statistics (total students, companies, drives, applications)
- **Company management** — approve, reject, blacklist, or reactivate company accounts
- **Student management** — view profiles, blacklist/unblacklist students
- **Placement drive oversight** — approve, reject, block, or unblock drives across all companies
- **Application monitoring** — view all applications system-wide, block or unblock individual applications
- **Cross-entity search** — search students by name/roll/email, companies by name

### 🏢 Company / Recruiter Portal

- **Dashboard** showing drive count, total applications, unique applicants, and shortlisted count
- **Profile management** — update company details, website, address, and description
- **Placement drive CRUD** — create, edit, close, and reopen drives with full job details (title, JD, location, salary, job type, min CGPA, skills, experience, benefits, deadline)
- **Application pipeline** — view all applications, shortlist, reject, or select candidates with feedback
- **Interview scheduling** — schedule interviews for shortlisted candidates with date, time, and details
- **Applicant profiles** — view student details and download resumes (access scoped to applicants only)
- **Async CSV export** — export all application data across drives as a CSV file (Celery background task)

### 🎓 Student Portal

- **Dashboard** with stats (available drives, applications, shortlisted, selected) and real-time notification feed
- **Profile management** — update personal details, education, skills, experience, CGPA, and resume (file upload)
- **Drive discovery** — browse all approved drives with **search & filter** by company name, position, and skills
- **Smart eligibility** — CGPA gating prevents ineligible applications; deadline enforcement
- **One-click apply / withdraw** — apply to open drives and withdraw pending applications
- **Application tracker** — view all applications with status, feedback, and interview details
- **Interview calendar** — dedicated view for upcoming interviews with date, company, and details
- **Company profiles** — view detailed company information from drive listings
- **Async CSV export** — export personal application history as a CSV file (Celery background task)

### 🔐 Authentication & Authorization

- **JWT-based authentication** via Flask-JWT-Extended
- **Role-based access control (RBAC)** using custom `@role_required` decorator
- **Composite identity tokens** encoding both role and user ID (`admin:1`, `student:5`, `company:3`)
- **Route guards** on both frontend (Vue Router `beforeEach`) and backend (decorator-protected endpoints)
- **Password hashing** with Werkzeug's `generate_password_hash` / `check_password_hash`
- **Blacklist enforcement** — blacklisted students/companies are blocked at login

### ⚡ Background Jobs (Celery)

| Task | Trigger | Description |
|------|---------|-------------|
| `interview_reminder` | Celery Beat (periodic) | Sends Google Chat webhook reminders for interviews scheduled within the next 48 hours |
| `monthly_placement_report` | Celery Beat (periodic) | Emails an HTML placement analytics report to every approved company |
| `student_csv_report` | On-demand (API call) | Generates a CSV of the student's application history and returns a download link |
| `company_csv_report` | On-demand (API call) | Generates a CSV of all applications across the company's drives |

### 📧 Notifications

- **Email** — SMTP-based email (via MailHog in development) for monthly placement reports with HTML tables and per-drive analytics
- **Google Chat** — Webhook-based interview reminders with student name, company, position, date, and details
- **In-app** — Student dashboard displays real-time notification feed (shortlisted, selected, rejected, interview scheduled, blocked)

### 🗄️ Caching

- **Redis-backed caching** via Flask-Caching for expensive queries (e.g., admin drives listing)
- Cache invalidation on data mutations (approve/reject/block/unblock drives)

---

## 🏗️ System Architecture

```
                         ┌─────────────────────┐
                         │     Vue Frontend     │
                         │   Vite + Bootstrap   │
                         └──────────┬──────────┘
                                    │
                              Axios + JWT
                                    │
                                    ▼
                         ┌─────────────────────┐
                         │   Flask REST API     │
                         │   JWT + RBAC         │
                         └──────────┬──────────┘
                                    │
                   ┌────────────────┼────────────────┐
                   │                │                │
                   ▼                ▼                ▼
              ┌─────────┐     ┌──────────┐     ┌─────────┐
              │ SQLite   │     │  Redis   │     │  APIs   │
              │   DB     │     │  Queue   │     │External │
              └─────────┘     └────┬─────┘     └─────────┘
                                   │
                         ┌─────────┴─────────┐
                         ▼                   ▼
                  ┌────────────┐      ┌────────────┐
                  │   Celery   │      │Celery Beat │
                  │   Worker   │      │ Scheduler  │
                  └─────┬──────┘      └─────┬──────┘
                        │                    │
              ┌─────────┼─────────┐          │
              ▼         ▼         ▼          ▼
           CSV Jobs  Reminders  Emails   Monthly Reports
```

### Backend Architecture

The backend is a **Flask REST API** that serves JSON responses to the Vue frontend. Key architectural decisions:

- **Single-module structure** — All models in `models.py`, all routes in `routes.py`, all tasks in `tasks.py`
- **Decorator-based RBAC** — The `@role_required("admin")` decorator extracts the role from the JWT identity string and enforces access control before any route handler executes
- **Celery integration** — Celery is initialized with Flask's app context via a custom `FlaskTask` class, ensuring database access within background tasks
- **Redis dual-purpose** — Redis serves as both the Celery message broker (DB 0) and the Flask-Caching backend (DB 1)
- **Static file serving** — Resumes are uploaded to `static/resumes/`; CSV exports are generated into `static/exports/`

### Frontend Architecture

The frontend is a **Vue 3 SPA** built with Vite and Bootstrap 5:

- **Component hierarchy** — Three layout components (`AdminLayout`, `CompanyLayout`, `StudentLayout`) each provide role-specific navigation sidebars with nested `<router-view>` for child pages
- **Service layer** — Axios instance with request interceptor (auto-attaches JWT) and response interceptor (clears tokens on 401)
- **Route guards** — Global `beforeEach` navigation guard redirects unauthenticated users to the appropriate sign-in page
- **Role-specific service modules** — `admin.js`, `company.js`, and `student.js` encapsulate API calls for each portal

### Database Design

```
┌────────────────┐       ┌──────────────────┐       ┌────────────────┐
│     Admin      │       │     Company      │       │    Student     │
├────────────────┤       ├──────────────────┤       ├────────────────┤
│ id (PK)        │       │ id (PK)          │       │ id (PK)        │
│ full_name      │       │ full_name        │       │ full_name      │
│ email (unique) │       │ email (unique)   │       │ roll_no (uniq) │
│ password       │       │ password         │       │ department     │
└────────────────┘       │ website          │       │ cgpa           │
                         │ address          │       │ resume_link    │
                         │ description      │       │ is_blacklisted │
                         │ is_approved      │       │ education      │
                         │ is_blacklisted   │       │ skills         │
                         └────────┬─────────┘       │ experience     │
                                  │                 │ email (unique) │
                                  │ 1:N             │ password       │
                                  ▼                 └───────┬────────┘
                         ┌──────────────────┐               │
                         │ PlacementDrive   │               │
                         ├──────────────────┤               │
                         │ id (PK)          │               │
                         │ title            │               │
                         │ job_description  │               │
                         │ job_location     │               │
                         │ salary_package   │               │
                         │ job_type         │               │
                         │ min_cgpa         │               │
                         │ deadline         │               │
                         │ required_skills  │               │
                         │ required_exp     │               │
                         │ benefits         │               │
                         │ status           │               │
                         │ company_id (FK)  │               │
                         └────────┬─────────┘               │
                                  │                         │
                                  │ 1:N                     │ 1:N
                                  ▼                         ▼
                         ┌──────────────────────────────────────┐
                         │            Application               │
                         ├──────────────────────────────────────┤
                         │ id (PK)                              │
                         │ student_id (FK → students)           │
                         │ drive_id (FK → placement_drives)     │
                         │ status (applied/shortlisted/         │
                         │         rejected/selected/blocked)   │
                         │ feedback                             │
                         │ interview_date                       │
                         │ interview_details                    │
                         │ applied_at                           │
                         └──────────────────────────────────────┘
```

**Relationships:**
- `Company` → `PlacementDrive` (one-to-many, cascade delete)
- `Student` → `Application` (one-to-many, cascade delete)
- `PlacementDrive` → `Application` (one-to-many, cascade delete)

### Background Job Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        Redis (localhost:6379)                    │
│                                                                 │
│   DB 0 ──── Celery Broker (message queue)                       │
│   DB 1 ──── Flask-Caching (response cache)                      │
│   DB 1 ──── Celery Result Backend (task results)                │
└─────────────────────────────────────────────────────────────────┘
                          │
            ┌─────────────┼─────────────┐
            ▼                           ▼
   ┌─────────────────┐        ┌─────────────────┐
   │  Celery Worker   │        │  Celery Beat     │
   │                  │        │  (Scheduler)     │
   │  Executes:       │        │                  │
   │  • CSV exports   │        │  Schedules:      │
   │  • Email reports │        │  • interview_    │
   │  • Chat reminders│        │    reminder      │
   └─────────────────┘        │  • monthly_      │
                               │    placement_    │
                               │    report        │
                               └─────────────────┘
```

---

## 🛠️ Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Frontend** | Vue.js 3.5 | Reactive SPA framework |
| **Build Tool** | Vite 8.1 | Lightning-fast HMR & bundling |
| **UI Framework** | Bootstrap 5.3 | Responsive component library |
| **HTTP Client** | Axios 1.18 | API communication with interceptors |
| **Routing** | Vue Router 5.1 | Client-side routing with navigation guards |
| **Backend** | Flask 3.0 | Lightweight Python REST API framework |
| **ORM** | SQLAlchemy 2.0 (Flask-SQLAlchemy 3.1) | Database abstraction layer |
| **Database** | SQLite | Serverless relational database |
| **Authentication** | Flask-JWT-Extended 4.7 | JWT token generation & validation |
| **Caching** | Flask-Caching 2.4 + Redis | Response caching with Redis backend |
| **Task Queue** | Celery 5.6 | Distributed task processing |
| **Scheduler** | Celery Beat | Periodic task scheduling (reports, reminders) |
| **Message Broker** | Redis 6.4 | Message broker & result backend for Celery |
| **Email** | smtplib + MailHog | SMTP email sending (MailHog for dev capture) |
| **Notifications** | Google Chat Webhooks | Interview reminders via chat integration |
| **Data Export** | Python `csv` module | Async CSV report generation |
| **Containerization** | Docker & Docker Compose | Multi-container orchestration for all 6 services |

---

## 🚀 Installation

### Option A: Docker Compose (Recommended — 1 Command)

Instead of managing six separate terminals, you can run the entire stack (Redis, MailHog, Flask Backend, Celery Worker, Celery Beat, and Vue Frontend) with Docker Compose:

#### Prerequisites
- **Docker** & **Docker Compose** (e.g., [Docker Desktop](https://www.docker.com/products/docker-desktop/))

#### 1. Clone & Start

```bash
git clone https://github.com/Ankurnathsingh/placement-portal-application-v2.git
cd placement-portal-application-v2

# (Optional) Copy .env.example to .env to customize JWT secret or Google Chat webhook
cp .env.example .env

# Build and start all 6 services
docker-compose up --build
```

That's it! All services are wired together automatically:
- **Vue Frontend:** `http://localhost:5173`
- **Flask Backend API:** `http://127.0.0.1:5000`
- **MailHog Web UI:** `http://localhost:8025`
- **Redis:** `localhost:6379`

The SQLite database and default admin account (`admin@college.com` / `admin123`) are initialized automatically on first startup.

To run in the background or stop:
```bash
docker-compose up -d --build   # Start in detached mode
docker-compose logs -f         # Follow logs
docker-compose down            # Stop all containers
```

---

### Option B: Manual Local Setup (6 Terminals)

#### Prerequisites

| Requirement | Version | Notes |
|------------|---------|-------|
| **Python** | 3.10+ | Backend runtime |
| **Node.js** | 18+ | Frontend tooling |
| **Redis** | 6+ | Message broker, result backend & cache |
| **MailHog** | Latest | Development SMTP server (required — see note below) |

### 1. Clone the Repository

```bash
git clone https://github.com/Ankurnathsingh/placement-portal-application-v2.git
cd placement-portal-application-v2
```

### 2. Backend Setup

```bash
# Navigate to the backend directory
cd backend

# Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate

# Install Python dependencies
pip install -r requirements.txt
```

### 3. Initialize the Database

```bash
# Creates the SQLite database and seeds the default admin account
python create_db.py
```

> **Default admin credentials:**
> - Email: `admin@college.com`
> - Password: `admin123`

### 4. Frontend Setup

```bash
# Navigate to the frontend directory
cd ../frontend

# Install Node.js dependencies
npm install
```

### 5. Redis Setup

Redis must be running for Celery and caching to work.

```bash
# Windows (WSL or Docker)
docker run -d --name redis -p 6379:6379 redis

# macOS (Homebrew)
brew install redis
brew services start redis

# Linux
sudo apt install redis-server
sudo systemctl start redis
```

### 6. MailHog Setup

The backend's email module (`application/mail.py`) is hardcoded to send SMTP through `localhost:1025`. Without MailHog (or another SMTP server on that port), any Celery task that sends email — monthly placement reports, for example — will raise a **connection refused** error.

MailHog captures all outgoing emails and exposes them in a web UI at `http://localhost:8025`.

```bash
# Docker
docker run -d --name mailhog -p 1025:1025 -p 8025:8025 mailhog/mailhog

# macOS (Homebrew)
brew install mailhog
mailhog

# Windows / Linux — download binary from:
# https://github.com/mailhog/MailHog/releases
# Then run the downloaded executable directly.
```

### 7. Environment Configuration

The application uses sensible defaults (no `.env` file required for local or Docker development), and supports overrides via environment variables (see `.env.example`):

| Setting | Default | Env Variable | Location |
|---------|---------|--------------|----------|
| Flask Secret Key | `this-is-a-secret-key` | `JWT_SECRET_KEY` | `application/config.py` |
| SQLite Database | `placement_portal.sqlite3` | `SQLALCHEMY_DATABASE_URI` | `instance/` directory |
| Redis Broker | `redis://localhost:6379/0` | `CELERY_BROKER_URL` | `celery_config.py` |
| Redis Cache Host | `localhost:6379` DB 1 | `REDIS_HOST` / `REDIS_PORT` | `app.py` |
| SMTP Host | `localhost:1025` | `SMTP_SERVER_HOST` / `SMTP_SERVER_PORT` | `application/mail.py` |
| Google Chat Webhook | *(needs configuration)* | `GCHAT_WEBHOOK_URL` | `application/tasks.py` |
| Frontend API URL | `http://127.0.0.1:5000` | `VITE_API_BASE_URL` | `frontend/src/services/api.js` |

> **Google Chat Webhooks:** To enable interview reminders via Google Chat, set `GCHAT_WEBHOOK_URL` in `.env` (or replace `YOUR WEBHOOK URL` in `application/tasks.py`). See [Google Chat Webhooks documentation](https://developers.google.com/chat/how-tos/webhooks).

---

## ▶️ Running the Application

The complete development environment requires **six running services**. Redis and MailHog can run as background services or Docker containers, so they don't necessarily require dedicated terminal windows — but if you're running everything locally without Docker, you'll need six terminals.

| # | Service | Default Address | Purpose |
|---|---------|----------------|---------|
| 1 | Redis | `localhost:6379` | Message broker, result backend & cache |
| 2 | MailHog | `localhost:1025` (SMTP) / `localhost:8025` (Web UI) | Development email capture |
| 3 | Flask Backend | `http://127.0.0.1:5000` | REST API server |
| 4 | Vue Frontend | `http://localhost:5173` | Vite dev server |
| 5 | Celery Worker | *(background process)* | Executes async tasks |
| 6 | Celery Beat | *(background process)* | Schedules periodic tasks |

### Terminal 1 — Redis

```bash
# If installed natively (Linux / macOS)
redis-server

# Or via Docker (runs in background, skip this terminal)
docker run -d --name redis -p 6379:6379 redis
```
> Redis must be running before starting Flask, Celery Worker, or Celery Beat.

### Terminal 2 — MailHog

```bash
# If installed natively
mailhog

# Or via Docker (runs in background, skip this terminal)
docker run -d --name mailhog -p 1025:1025 -p 8025:8025 mailhog/mailhog
```
> MailHog web UI available at `http://localhost:8025` — all emails sent by the app appear here.

### Terminal 3 — Flask Backend

```bash
cd backend
venv\Scripts\activate        # or source venv/bin/activate
python app.py
```
> Flask API runs at `http://127.0.0.1:5000`

### Terminal 4 — Vue Frontend

```bash
cd frontend
npm run dev
```
> Vite dev server runs at `http://localhost:5173`

### Terminal 5 — Celery Worker

```bash
cd backend
venv\Scripts\activate
celery -A app:celery worker --loglevel=info --pool=solo
```
> Processes background tasks (CSV exports, email reports, chat reminders)

### Terminal 6 — Celery Beat Scheduler

```bash
cd backend
venv\Scripts\activate
celery -A app:celery beat --loglevel=info
```
> Triggers periodic tasks (interview reminders, monthly placement reports)

---

## 📡 API Overview

All endpoints return JSON. Authentication uses `Bearer <JWT>` in the `Authorization` header.

### Authentication

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/signin` | Sign in (email, password, role) → JWT token |
| `POST` | `/signup` | Register as student (multipart form) or company |

### Admin Endpoints (`@role_required("admin")`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/admin/dashboard` | Aggregate platform statistics |
| `GET` | `/admin/students` | List all students |
| `GET` | `/admin/students/:id` | Student detail with resume URL |
| `PATCH` | `/admin/students/:id/blacklist` | Blacklist a student |
| `PATCH` | `/admin/students/:id/unblacklist` | Reactivate a student |
| `GET` | `/admin/companies` | List all companies |
| `GET` | `/admin/companies/:id` | Company detail with approval status |
| `PATCH` | `/admin/companies/:id/approve` | Approve a company |
| `PATCH` | `/admin/companies/:id/reject` | Reject a company |
| `PATCH` | `/admin/companies/:id/blacklist` | Blacklist (+ block all drives) |
| `PATCH` | `/admin/companies/:id/unblacklist` | Reactivate (+ restore drives) |
| `GET` | `/admin/drives` | List all placement drives *(cached)* |
| `GET` | `/admin/drives/:id` | Drive detail |
| `PATCH` | `/admin/drives/:id/approve` | Approve a drive |
| `PATCH` | `/admin/drives/:id/reject` | Reject a drive |
| `PATCH` | `/admin/drives/:id/block` | Block a drive |
| `PATCH` | `/admin/drives/:id/unblock` | Unblock a drive |
| `GET` | `/admin/applications` | List all applications |
| `PATCH` | `/admin/applications/:id/block` | Block an application |
| `PATCH` | `/admin/applications/:id/unblock` | Unblock an application |
| `GET` | `/admin/search?type=...&query=...` | Search students or companies |

### Company Endpoints (`@role_required("company")`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/company/dashboard` | Company-specific statistics |
| `GET` | `/company/profile` | Company profile details |
| `PATCH` | `/company/profile` | Update profile |
| `GET` | `/company/drives` | List own placement drives |
| `POST` | `/company/drives` | Create a new drive |
| `GET` | `/company/drives/:id` | Drive detail |
| `PATCH` | `/company/drives/:id` | Update drive details |
| `PATCH` | `/company/drives/:id/close` | Close a drive |
| `PATCH` | `/company/drives/:id/open` | Reopen a closed drive |
| `GET` | `/company/applications` | All applications across drives |
| `GET` | `/company/drives/:id/applications` | Applications for a specific drive |
| `PATCH` | `/company/applications/:id/status` | Update status (shortlist/select/reject) |
| `POST` | `/company/applications/:id/interview` | Schedule an interview |
| `GET` | `/company/students/:id` | Applicant student profile |
| `POST` | `/company/export-applications` | Trigger async CSV export |

### Student Endpoints (`@role_required("student")`)

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/student/dashboard` | Stats + notification feed |
| `GET` | `/student/profile` | Student profile details |
| `PATCH` | `/student/profile` | Update profile (multipart form) |
| `GET` | `/student/drives` | Browse approved drives (with search) |
| `GET` | `/student/drives/:id` | Drive detail with application status |
| `POST` | `/student/drives/:id/apply` | Apply to a drive |
| `DELETE` | `/student/applications/:id/withdraw` | Withdraw an application |
| `GET` | `/student/applications` | List all applications |
| `GET` | `/student/interviews` | Upcoming interviews |
| `GET` | `/student/companies/:id` | Company public profile |
| `POST` | `/student/export-applications` | Trigger async CSV export |

### Background Job Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/csv-result/:task_id` | Check CSV export task status |
| `GET` | `/download-csv/:filename` | Download generated CSV file |
| `GET` | `/api/send-monthly-report` | Manually trigger monthly report |

---

## 📁 Project Structure

```
placement-portal-application-v2/
│
├── .env.example                    # Optional environment variable overrides
├── .gitignore                      # Root gitignore (excludes .env)
├── docker-compose.yml              # Multi-container setup (6 services)
├── README.md
│
├── backend/
│   ├── Dockerfile                  # Backend & Celery container image
│   ├── .dockerignore               # Excludes local venv, cache, and runtime files
│   ├── app.py                      # Flask app factory, Celery init, Beat schedules
│   ├── celery_config.py            # Celery broker/backend configuration
│   ├── create_db.py                # Manual database reset & admin seeding script
│   ├── init_db.py                  # Idempotent DB & admin init (used by Docker)
│   ├── requirements.txt            # Python dependencies
│   │
│   ├── application/
│   │   ├── config.py               # Flask configuration classes
│   │   ├── models.py               # SQLAlchemy models (Admin, Student, Company,
│   │   │                           #   PlacementDrive, Application)
│   │   ├── routes.py               # All REST API endpoints (~2300 lines)
│   │   ├── security.py             # JWT identity & lookup handlers
│   │   ├── celery_init.py          # Celery-Flask integration
│   │   ├── tasks.py                # Celery tasks (reminders, reports, CSV exports)
│   │   └── mail.py                 # SMTP email utility
│   │
│   ├── instance/
│   │   └── placement_portal.sqlite3  # SQLite database (auto-generated)
│   │
│   └── static/
│       ├── resumes/                # Uploaded student resumes
│       └── exports/                # Generated CSV export files
│
└── frontend/
    ├── Dockerfile                  # Frontend Vite dev container image
    ├── .dockerignore               # Excludes node_modules and dist builds
    ├── index.html                  # SPA entry point
    ├── package.json                # Node.js dependencies & scripts
    ├── package-lock.json           # Locked dependency versions
    ├── vite.config.js              # Vite build configuration
    │
    └── src/
        ├── main.js                 # Vue app bootstrap (Bootstrap CSS/JS import)
        ├── App.vue                 # Root component with <router-view>
        ├── routes.js               # Vue Router config with navigation guards
        ├── style.css               # Global custom styles
        │
        ├── services/
        │   ├── api.js              # Axios instance (API_BASE_URL, JWT interceptor)
        │   ├── admin.js            # Admin API service functions
        │   ├── company.js          # Company API service functions
        │   └── student.js          # Student API service functions
        │
        └── components/
            ├── HomePage.vue        # Landing page with role-based sign-in
            ├── SigninPage.vue      # Role-parameterized login form
            ├── SignupPage.vue      # Student & company registration
            │
            ├── admin/
            │   ├── AdminLayout.vue     # Admin sidebar + nested router-view
            │   ├── Dashboard.vue       # Admin stats dashboard
            │   ├── Students.vue        # Student list management
            │   ├── StudentDetail.vue   # Individual student profile
            │   ├── Companies.vue       # Company list management
            │   ├── CompanyDetail.vue   # Individual company profile
            │   ├── Drives.vue          # Placement drive management
            │   ├── DriveDetail.vue     # Individual drive details
            │   ├── Applications.vue    # Application oversight
            │   └── Search.vue          # Cross-entity search
            │
            ├── company/
            │   ├── CompanyLayout.vue    # Company sidebar + nested router-view
            │   ├── Dashboard.vue       # Company stats dashboard
            │   ├── Profile.vue         # Company profile view
            │   ├── ProfileEdit.vue     # Edit company profile
            │   ├── Drives.vue          # Own placement drives list
            │   ├── DriveCreate.vue     # Create new placement drive
            │   ├── DriveDetail.vue     # Drive detail view
            │   ├── DriveEdit.vue       # Edit placement drive
            │   ├── Applications.vue    # All applications (with status management)
            │   ├── DriveApplications.vue # Applications for a specific drive
            │   └── StudentDetail.vue   # Applicant profile view
            │
            └── student/
                ├── StudentLayout.vue   # Student sidebar + nested router-view
                ├── Dashboard.vue       # Student stats + notifications
                ├── Profile.vue         # Student profile view
                ├── ProfileEdit.vue     # Edit profile (with resume upload)
                ├── Drives.vue          # Browse & search drives
                ├── DriveDetail.vue     # Drive detail + apply
                ├── Applications.vue    # Application history + CSV export
                ├── Interviews.vue      # Upcoming interviews calendar
                └── CompanyDetail.vue   # Company public profile
```

---

## 🔄 Application Workflow

### Company Onboarding & Placement Drive Lifecycle

```
Company Registers ──→ Admin Reviews ──→ Approved ──→ Company Creates Drive
                           │                              │
                        Rejected                    Admin Reviews Drive
                                                          │
                                              ┌───────────┼───────────┐
                                              ▼           ▼           ▼
                                          Approved     Rejected    Blocked
                                              │
                                    Students Can Apply
                                              │
                              ┌────────────────┼────────────────┐
                              ▼                ▼                ▼
                          Shortlisted      Rejected         Selected
                              │
                     Interview Scheduled
                              │
                     Interview Reminder
                     (Google Chat + Celery Beat)
```

### Student Application Flow

```
Student Signs Up ──→ Browses Approved Drives ──→ Checks Eligibility (CGPA ≥ min)
                                                          │
                                                ┌─────────┴─────────┐
                                                ▼                   ▼
                                           Eligible           Ineligible
                                                │              (Blocked)
                                          Submits Application
                                                │
                                    ┌───────────┼──────────┐
                                    ▼           ▼          ▼
                              Shortlisted   Rejected   Selected ✅
                                    │
                            Interview Scheduled
                                    │
                         Notification on Dashboard
```

### Async Export Flow

```
User Clicks "Export CSV" ──→ POST /export-applications ──→ Celery Task Queued
                                                                   │
                                                            Task Processing
                                                                   │
                                                          CSV File Generated
                                                          (static/exports/)
                                                                   │
Frontend Polls ──→ GET /csv-result/:task_id ──→ Status: "completed"
                                                        │
                                              GET /download-csv/:filename
                                                        │
                                                  📥 CSV Downloaded
```

---


## ⚠️ Known Limitations

- **No password reset** — Users cannot reset forgotten passwords
- **No pagination** — All list endpoints return full datasets (may slow down with large data)
- **SQLite concurrency** — Single-writer limitation; not suitable for production-scale multi-user workloads
- **No WebSocket** — Students must refresh to see new notifications (no real-time push)
- **No file type validation** — Resume uploads accept any file type (no PDF/DOCX restriction)
- **CORS open** — CORS is configured to allow all origins (`flask-cors` default)
- **JWT tokens don't expire** — No token expiry or refresh token mechanism configured
- **Google Chat webhook** — Requires manual configuration; no fallback notification channel
- **No test suite** — No unit or integration tests included

---

## 🔮 Future Improvements

- [ ] **Pagination & infinite scroll** for all list views
- [ ] **WebSocket notifications** via Flask-SocketIO for real-time status updates
- [ ] **PostgreSQL migration** for production-grade concurrency and performance
- [ ] **Email verification** on signup with activation links
- [ ] **Password reset flow** via email tokens
- [ ] **File type validation** and virus scanning for resume uploads
- [ ] **Token refresh** mechanism with short-lived access tokens
- [ ] **Admin analytics dashboard** with charts (Chart.js / D3.js)
- [ ] **Bulk operations** — approve/reject multiple drives or applications at once
- [ ] **Comprehensive test suite** — pytest + Vue Test Utils
- [x] **Docker Compose** setup for one-command deployment
- [ ] **CI/CD pipeline** with automated testing and deployment

---

<div align="center">

Made with ❤️

</div>

# RunQuest - Run your route, complete the quest

A Django-based fitness gamification web application where users record walking/jogging activities, complete location-based challenges at Points of Interest (POIs), earn points, and unlock achievements.

## Deployment

**Live Application**: https://runquest.onrender.com

**GitHub Repository**: https://github.com/Xendrome67/RunQuest-Abarquez-Jeno-G2

## Features

### Project Development 1 (Account Feature)
- **Account Registration**: Users can create accounts with validation (required fields, valid email, unique username/email, password confirmation)
- **Login/Logout**: Secure authentication with email or username, session management
- **Role-Based Dashboards**: Two roles (Admin & Player) with protected, role-specific dashboards
- **User Profile**: View and edit profile information (name, email, phone, profile photo)
- **Security**: Passwords hashed using Django's built-in authentication, CSRF protection, secure sessions

### Project Development 2 (Core Features)

#### Activity Recording (F-04)
- **Activity Recording**: Record walks and jogs with distance, duration, start/end times
- **Activity History**: Paginated list of all recorded activities with filtering
- **Activity Details**: View complete activity information including pace and speed calculations
- **Activity Management**: Edit and delete recorded activities with confirmation
- **Dashboard Statistics**: Real-time activity stats including:
  - Total activities, distance, and time
  - Activity type breakdown (Walks vs Jogs)
  - Weekly and monthly summaries
  - Average pace calculation
- **Role-Based Access**: Only Players can record and view activities; Admins cannot access player features
- **Data Isolation**: Users can only access and modify their own activities
- **Input Validation**: Server-side validation for time consistency, positive values, duration matching

#### Points of Interest (F-05)
- **POI Management (Admin)**: Full CRUD for Points of Interest with GPS coordinates, metadata, and QR tokens
- **POI Browsing (Player)**: Explore all active POIs with search, category filtering, and distance calculation
- **POI Details**: View POI information including associated challenges and map coordinates
- **QR Token Generation**: Auto-generated unique QR codes for location verification

#### Location Challenges (F-06)
- **Challenge Management (Admin)**: Create challenges linked to POIs with GPS/QR verification modes
- **Challenge Participation (Player)**: Browse, join, and track progress on active challenges
- **Verification System**: GPS proximity (100m radius) and QR code token verification
- **24-Hour Bonus**: Double points for completions within 24 hours of joining
- **Time Windows**: Optional availability windows for seasonal/time-limited challenges
- **Difficulty Levels**: Easy/Medium/Hard with point multipliers (1x/1.5x/2x)

#### Points & Achievements (F-07)
- **Points System**: Base points + time bonuses (24hr) + difficulty multipliers
- **Points Ledger**: Immutable record of all point transactions (earned/spent)
- **Achievement System**: 3 criteria types - challenges_completed, total_distance, total_points
- **Auto-Unlock**: Achievements automatically unlock when criteria are met
- **Progress Tracking**: Real-time progress bars for unearned achievements
- **Player Stats**: Total points, challenges completed, distance covered, achievements unlocked

#### Content Administration (F-08)
- **Admin-Only CRUD**: Dedicated management interfaces for POIs, Challenges, and Achievements
- **List Views**: Filterable, searchable tables with active/inactive status toggles
- **Form Validation**: Comprehensive server-side validation for all content types
- **Quick Links**: Dashboard shortcuts to all content management sections
- **Content Statistics**: Real-time counts of POIs, challenges, and achievements

## Tech Stack

- **Backend**: Django 6.1.3
- **Database**: PostgreSQL (Supabase compatible) / SQLite (development)
- **Frontend**: Django Templates with Bootstrap 5.3
- **Environment**: Python 3.12+

## Tech Stack

- **Backend**: Django 6.1.3
- **Database**: PostgreSQL (Supabase compatible)
- **Frontend**: Django Templates with Bootstrap 5.3
- **Environment**: Python 3.12+

## Project Structure

```
RunQuest/
├── accounts/                 # Accounts app
│   ├── migrations/          # Database migrations (Activity, POI, Challenge, Achievement models)
│   ├── templates/accounts/  # All feature templates
│   │   ├── activity_list.html
│   │   ├── activity_form.html
│   │   ├── activity_detail.html
│   │   ├── activity_confirm_delete.html
│   │   ├── customer_dashboard.html
│   │   ├── admin_dashboard.html
│   │   ├── profile.html
│   │   ├── profile_edit.html
│   │   ├── login.html
│   │   ├── register.html
│   │   ├── poi_list.html
│   │   ├── poi_detail.html
│   │   ├── challenge_list.html
│   │   ├── challenge_detail.html
│   │   ├── my_challenges.html
│   │   ├── verify_challenge.html
│   │   ├── achievement_list.html
│   │   └── admin/
│   │       ├── poi_list.html
│   │       ├── poi_form.html
│   │       ├── poi_confirm_delete.html
│   │       ├── challenge_list.html
│   │       ├── challenge_form.html
│   │       ├── challenge_confirm_delete.html
│   │       ├── achievement_list.html
│   │       ├── achievement_form.html
│   │       └── achievement_confirm_delete.html
│   ├── admin.py            # Admin configuration
│   ├── forms.py            # All forms (registration, login, profile, activity, POI, challenge, achievement)
│   ├── models.py           # Custom User, Activity, POI, Challenge, UserChallenge, Achievement, UserAchievement, PointsLedger
│   ├── signals.py          # Django signals (auto-create profile, achievement unlocking)
│   ├── urls.py             # URL routing for all features
│   └── views.py            # Views for all features
├── im2_project/            # Project settings
│   ├── settings.py         # Django settings
│   └── urls.py             # Main URL configuration
├── static/                 # Static files (CSS, JS, images)
│   └── css/style.css       # RunQuest design system
├── media/                  # Media uploads (profile photos)
├── templates/              # Base templates
│   └── base.html           # Base template with RunQuest navbar
├── docs/                   # Documentation
│   └── RunQuest-Abarquez-Jeno-G2-PD2.md  # PD2 Completion Report
├── .env                    # Environment variables (not in git)
├── .gitignore              # Git ignore rules
├── manage.py               # Django management script
└── requirements.txt        # Python dependencies
```

## Setup Instructions

### 1. Prerequisites

- Python 3.12+
- PostgreSQL 14+ (or Supabase account)
- Git

### 2. Clone and Setup

```bash
# Clone the repository
git clone <repository-url>
cd IM2-Project

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

#### Option A: Local PostgreSQL

1. Install PostgreSQL and create a database:
```sql
CREATE DATABASE im2_db;
CREATE USER postgres WITH PASSWORD 'your_password';
GRANT ALL PRIVILEGES ON DATABASE im2_db TO postgres;
```

#### Option B: Supabase (PostgreSQL)

1. Create a new project at [supabase.com](https://supabase.com)
2. Go to Settings > Database to get connection details
3. Use the connection string or individual parameters

### 4. Environment Configuration

Copy `.env.example` to `.env` and update the values:

```bash
cp .env.example .env
```

Edit `.env` with your settings:
```env
SECRET_KEY=your-secure-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

DB_NAME=im2_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
```

### 5. Run Migrations

```bash
python manage.py migrate
```

### 6. Create Superuser (Optional)

```bash
python manage.py createsuperuser
```

### 7. Run Development Server

```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` to access the application.

## Usage

### Registration
1. Navigate to `/accounts/register/`
2. Fill in username, email, role (Admin/Player), phone (optional), password
3. Submit to create account

### Login
1. Navigate to `/accounts/login/`
2. Enter email/username and password
3. Redirected to role-based dashboard

### Dashboards
- **Admin Dashboard** (`/accounts/dashboard/admin/`): User statistics, recent users, quick actions
- **Player Dashboard** (`/accounts/dashboard/customer/`): Activity statistics, recent activities, quick actions

### Activity Recording (Players Only)
1. From Player Dashboard, click "Record Activity" or navigate to `/accounts/activities/new/`
2. Select activity type (Walk or Jog)
3. Enter start time, end time, duration (seconds), distance (meters)
4. Click "Save Activity" - validation ensures data consistency
5. View all activities at `/accounts/activities/`
6. Click on any activity to view details, edit, or delete

### Profile
- View profile: `/accounts/profile/`
- Edit profile: `/accounts/profile/edit/`

### Admin Panel
Access Django admin at `/admin/` (requires superuser)

## Role-Based Access Control

- **Admin**: Full access to admin dashboard, can view all users, manage content (POIs, challenges, achievements via Django admin)
- **Player**: Access to player dashboard with activity recording, history, and statistics; can only view/edit own profile and activities
- **URL Protection**: Users cannot access other roles' dashboards via direct URL
- **Activity Isolation**: Players can only access their own activity records

## Security Features

- Password hashing via Django's PBKDF2
- CSRF protection on all forms
- SQL injection prevention via ORM
- XSS protection via template auto-escaping
- Secure session management
- Environment-based configuration

## Development

### Running Tests
```bash
python manage.py test
```

### Code Style
```bash
# Install development dependencies
pip install black flake8 isort

# Format code
black .
isort .

# Lint
flake8
```

## Deployment

### Production Checklist

1. Set `DEBUG=False` in `.env`
2. Generate a strong `SECRET_KEY`
3. Configure `ALLOWED_HOSTS` for your domain
4. Use PostgreSQL with SSL
5. Set up static file serving (nginx, WhiteNoise, or CDN)
6. Configure HTTPS
7. Set up database backups
8. Configure logging

### Docker (Optional)

```dockerfile
FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
EXPOSE 8000

CMD ["gunicorn", "im2_project.wsgi:application", "--bind", "0.0.0.0:8000"]
```

## License

This project is for educational purposes.

## Test Accounts

| Role | Username | Email | Password |
|------|----------|-------|----------|
| Admin | `admin_user` | admin@runquest.test | `AdminPass123!` |
| Player | `player_one` | player1@runquest.test | `PlayerPass123!` |
| Player | `player_two` | player2@runquest.test | `PlayerPass123!` |

> **Note**: These accounts are created after running migrations. Register new accounts via `/accounts/register/` if needed.

## Deployment Steps (Render + Supabase)

### Prerequisites
- GitHub account
- Render account (free tier)
- Supabase project (PostgreSQL)

### 1. Prepare Supabase Database
1. Create a Supabase project at [supabase.com](https://supabase.com)
2. Go to **Settings → Database → Connection pooling**
3. Enable pooling (Transaction mode)
4. Note the pooler host: `aws-0-<region>.pooler.supabase.com` (e.g., `aws-0-ap-southeast-1.pooler.supabase.com`)
5. Database credentials:
   - **DB_NAME**: `postgres`
   - **DB_USER**: `postgres.<project-ref>` (e.g., `postgres.xvuigjsqxzmikbzaqaxs`)
   - **DB_PASSWORD**: Your Supabase database password
   - **DB_HOST**: Pooler host from step 4
   - **DB_PORT**: `6543`

### 2. Deploy to Render
1. Fork/clone this repository to your GitHub
2. Go to [Render Dashboard](https://dashboard.render.com) → **New → Web Service**
3. Connect your GitHub repository
4. Configure:
   - **Name**: `runquest` (or your preferred name)
   - **Region**: Singapore (closest to ap-southeast-1)
   - **Branch**: `main`
   - **Runtime**: Python 3
   - **Build Command**: `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate --noinput`
   - **Start Command**: `gunicorn im2_project.wsgi:application --bind 0.0.0.0:$PORT --workers 3 --timeout 120`
   - **Plan**: Free

5. Add Environment Variables in Render Dashboard:
   ```
   SECRET_KEY=<auto-generated or your own>
   DEBUG=False
   ALLOWED_HOSTS=runquest.onrender.com,.onrender.com
   CSRF_TRUSTED_ORIGINS=https://runquest.onrender.com
   USE_SQLITE=False
   DB_NAME=postgres
   DB_USER=postgres.xvuigjsqxzmikbzaqaxs
   DB_PASSWORD=<your-supabase-password>
   DB_HOST=aws-0-ap-southeast-1.pooler.supabase.com
   DB_PORT=6543
   PYTHON_VERSION=3.12.0
   ```

6. Click **Create Web Service** - Render will build and deploy automatically

### 3. Post-Deployment
1. Wait for build to complete (check logs for any errors)
2. Visit your deployed URL (e.g., `https://runquest.onrender.com`)
3. Test login with the test accounts above
4. Verify all features work: registration, activities, POIs, challenges, achievements

### 4. Custom Domain (Optional)
1. In Render Dashboard → Settings → Custom Domains
2. Add your domain and configure DNS
3. Update `ALLOWED_HOSTS` and `CSRF_TRUSTED_ORIGINS` with your custom domain

## GitHub Workflow (PD4)

### Branching Strategy
- `main` - Stable production-ready code (deployed to Render)
- `develop` - Integration branch
- `deploy/production-settings` - Production configuration changes
- `feature/*` - Feature branches

### Pull Requests for Deployment
1. `deploy/production-settings` → `develop` (production config)
2. `develop` → `main` (release to production)

## GitHub Workflow (PD2)

### Branching Strategy
- `main` - Stable production-ready code
- `develop` - Integration branch
- `feature/activity-recording` - Core activity recording feature (F-04)
- `feature/activity-statistics` - Dashboard statistics enhancement
- `feature/poi-challenges` - POIs, Challenges, Points/Achievements, Content Admin (F-05 through F-08)

### Pull Requests
1. `feature/activity-recording` → `develop` (merged)
2. `feature/activity-statistics` → `develop` (merged)
3. `feature/poi-challenges` → `develop` (pending)
4. `develop` → `main` (merged)

### Key Commits
- `added activity recording` - Core CRUD feature implementation
- `added activity statistics` - Dashboard statistics enhancement
- `feat: Implement F-05 POIs, F-06 Challenges, F-07 Points/Achievements, F-08 Content Admin` - Gamification core features

## Author

RunQuest - Abarquez-Jeno-G2
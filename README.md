# AeroCar Fleet Management

AeroCar is a corporate fleet management system built with Python, Flask, and PostgreSQL, designed to handle vehicle reservations, driver approvals, and maintenance tracking within a containerized environment.

## Features
- **Vehicle Management**: Track owned and rented vehicles, mileage, and maintenance schedules.
- **Reservation System**: Book vehicles with mandatory check-in/check-out processes.
- **Driver Portal**: Request driver status by submitting CNH (License) details for admin approval.
- **Carpooling**: Request and manage carpools for existing reservations.
- **Incidents & Fines**: Automatic association of traffic fines with responsible drivers based on reservation timestamps.
- **Multi-Unit Support**: Segregated data for different company branches/units.

## Tech Stack
- **Backend**: Python 3.12+ / Flask
- **ORM**: SQLAlchemy (PostgreSQL)
- **Migrations**: Flask-Migrate (Alembic)
- **Infrastructure**: Docker & Docker Compose
- **Front-end**: Jinja2 Templates & Vanilla JS

## Setup
1. Clone the repository.
2. Configure `.env` based on `.env.example`.
3. Build and start the environment: `docker compose up --build -d`.
4. Initialize the database: `docker compose exec web flask bootstrap`.

---
*Developed for the Aero Ecosystem.*

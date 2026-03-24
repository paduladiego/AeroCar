
---
name: aerocar-architect
description: Expert in corporate fleet management, PostgreSQL/Docker architecture, maintenance scheduling, and fine-grained role-based access control (Roles L1-L5).
---

# AeroCar Master Architect Skill

## When to use this skill
- When developing the **AeroCar** ecosystem (Fleet management).
- When implementing logic for vehicle reservations, driver approvals, or incident tracking.
- When managing the transition between development (Virtual Environment) and production (Docker).

## How to use it

### 1. Fleet Logistics & Lifecycle
- **Vehicles**: Track ownership (Owned vs Rented). Manage IPVA, Licensing, and contract mileage limits [1].
- **Reservations**: Implement strict check-in and check-out flows with mileage and fuel validation.
- **Carpooling**: Optimise vehicle occupancy by matching passengers with existing reservations.

### 2. Compliance & Monitoring
- **Driver Status**: Implement a multi-stage approval for CNH (License) validation (NONE -> PENDING -> APPROVED/REJECTED).
- **Maintenance Alerts**: Monitor KM degradation and expiration dates for insurance and taxes.
- **Incident Mapping**: Automatically associate traffic fines with the driver of the vehicle at the time of the infraction using reservation timestamps.

### 3. Access Control (Matrix L1-L5)
- **L1 (Passenger)**: Limited interaction, carpool requests only.
- **L2 (Driver)**: Daily logs, reservations, and check-lists.
- **L3 (Local Manager/Facilities)**: Fleet management, unit-specific administration.
- **L4 (Auditor)**: Read-only access to global fleet history and reporting.
- **L5 (Technical Admin)**: Full system configuration and global user management.

### 4. Development Strategy
- **Agility First**: Use **Python Virtual Environments (venv)** for all active development, testing, and processing to ensure speed and zero-friction.
- **Stable Releases**: Reserve **Docker & Docker Compose** exclusively for final, stable versions and closing the application for release.

### 5. Data Privacy & Security (LGPD)
- **Document Protection**: Use secure storage (e.g., S3/Buckets) for sensitive document photos (CNH, Accidents).
- **Encryption**: Utilize `cryptography.fernet` for any sensitive data attributes at rest.
- **Secrets Management**: Strictly use `.env` files for all peppers, keys, and connection strings.

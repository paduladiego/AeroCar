from flask import Blueprint, render_template, session, redirect, url_for, flash
from datetime import datetime, timezone, timedelta
from models import User, Vehicle, DriverStatus

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@dashboard_bp.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
        
    user_role = session.get('user_role', '')
    if 'MGR' not in user_role and 'ADMIN' not in user_role:
        flash('Acesso restrito para Facilities/Admin.', 'danger')
        return redirect(url_for('auth.login'))
        
    user = User.query.get(session.get('user_id'))
    is_admin = 'ADMIN' in user_role        
    now = datetime.now(timezone.utc).date()
    
    # Manutenção preventiva e corretiva
    maintenance_query = Vehicle.query.filter(
        (Vehicle.next_maintenance_date <= now + timedelta(days=15)) |
        (Vehicle.status == 'MAINTENANCE')
    )
    if not is_admin:
        maintenance_query = maintenance_query.filter(Vehicle.unit_id == user.unit_id)
    maintenance_alerts = maintenance_query.all()
    
    # CNHs vencendo
    cnh_query = User.query.filter(
        User.license_expiry_date <= now + timedelta(days=30),
        User.driver_status == DriverStatus.APPROVED
    )
    if not is_admin:
        cnh_query = cnh_query.filter(User.unit_id == user.unit_id)
    cnh_alerts = cnh_query.all()
    
    # Alertas legais (Tax, License)
    tax_alerts = Vehicle.query.filter(
        (Vehicle.tax_expiry <= now + timedelta(days=30)) | 
        (Vehicle.legal_license_expiry <= now + timedelta(days=30))
    ).all()
    
    # Alertas de locadoras
    renting_alerts = Vehicle.query.filter(
        Vehicle.ownership_type == 'RENTED',
        Vehicle.contract_mileage_limit - Vehicle.current_mileage <= 1000
    ).all()

    return render_template(
        'dashboard/facilities_dashboard.html',
        maintenance_alerts=maintenance_alerts,
        cnh_alerts=cnh_alerts,
        tax_alerts=tax_alerts,
        renting_alerts=renting_alerts
    )

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Vehicle, Unit, UserRole, DriverStatus, VehicleStatus, OwnershipType
import uuid

facilities_bp = Blueprint('facilities', __name__, url_prefix='/facilities')

def is_facilities():
    role = session.get('user_role', '')
    # Busca por palavras-chave nos novos labels em Português
    return 'Facilities' in role or 'Administrador' in role or 'Auditoria' in role

@facilities_bp.before_request
def check_access():
    if 'user_id' not in session or not is_facilities():
        flash('Acesso restrito ao time de Facilities / Administrativo.', 'danger')
        return redirect(url_for('auth.login'))
    
    # Bloquear POST para Auditor em Facilities também
    if request.method == 'POST' and session.get('user_role') == UserRole.AUDITOR_L4:
        flash('Auditores possuem apenas acesso de visualização.', 'warning')
        return redirect(request.referrer or url_for('facilities.list_vehicles'))

# --- Gestão de Motoristas ---

@facilities_bp.route('/drivers')
def list_drivers():
    pending_drivers = User.query.filter_by(driver_status=DriverStatus.PENDING).all()
    approved_drivers = User.query.filter_by(driver_status=DriverStatus.APPROVED).all()
    return render_template('facilities/drivers_list.html', pending=pending_drivers, approved=approved_drivers)

@facilities_bp.route('/drivers/approve/<uuid:user_id>', methods=['POST'])
def approve_driver(user_id):
    if str(user_id) == session.get('user_id'):
        flash('Segurança: Você não pode aprovar sua própria solicitação de motorista. Peça a outro administrador ou colega de Facilities.', 'danger')
        return redirect(url_for('facilities.list_drivers'))

    user = User.query.get_or_404(user_id)
    user.driver_status = DriverStatus.APPROVED
    # Mantém a Role se for Facilities/Admin, senão vira Operacional L2
    if user.role == UserRole.USER_L1:
        user.role = UserRole.OPERATIONAL_L2
    
    db.session.commit()
    flash(f'Motorista {user.full_name} aprovado com sucesso.', 'success')
    return redirect(url_for('facilities.list_drivers'))

@facilities_bp.route('/drivers/reject/<uuid:user_id>', methods=['POST'])
def reject_driver(user_id):
    user = User.query.get_or_404(user_id)
    user.driver_status = DriverStatus.REJECTED
    db.session.commit()
    flash(f'Solicitação de {user.full_name} recusada.', 'warning')
    return redirect(url_for('facilities.list_drivers'))

# --- Gestão de Veículos ---

@facilities_bp.route('/vehicles')
def list_vehicles():
    vehicles = Vehicle.query.all()
    return render_template('facilities/vehicles_list.html', vehicles=vehicles)

@facilities_bp.route('/vehicles/add', methods=['GET', 'POST'])
def add_vehicle():
    if request.method == 'POST':
        new_v = Vehicle(
            license_plate=request.form['license_plate'].upper(),
            brand=request.form['brand'],
            model=request.form['model'],
            color=request.form['color'],
            manufacture_year=int(request.form['manufacture_year']),
            passenger_capacity=int(request.form['passenger_capacity']),
            ownership_type=request.form['ownership_type'],
            unit_id=request.form.get('unit_id'),
            status=VehicleStatus.AVAILABLE
        )
        
        if new_v.ownership_type == OwnershipType.RENTED:
            new_v.contract_mileage_limit = int(request.form.get('mileage_limit', 0))
            
        db.session.add(new_v)
        db.session.commit()
        flash('Veículo cadastrado com sucesso!', 'success')
        return redirect(url_for('facilities.list_vehicles'))
        
    units = Unit.query.filter_by(is_active=True).all()
    return render_template('facilities/vehicle_form.html', units=units)

@facilities_bp.route('/vehicles/status/<uuid:vehicle_id>', methods=['POST'])
def update_vehicle_status(vehicle_id):
    vehicle = Vehicle.query.get_or_404(vehicle_id)
    new_status = request.form.get('status')
    if new_status in [VehicleStatus.AVAILABLE, VehicleStatus.MAINTENANCE, VehicleStatus.CLEANING, VehicleStatus.RESERVED_SPECIAL]:
        vehicle.status = new_status
        db.session.commit()
        flash(f'Status do veículo {vehicle.license_plate} atualizado para {new_status}.', 'info')
    return redirect(url_for('facilities.list_vehicles'))

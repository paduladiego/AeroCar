from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, Incident, Vehicle, Reservation, User
from datetime import datetime, timezone, timedelta
import uuid

incidents_bp = Blueprint('incidents', __name__, url_prefix='/incidents')

@incidents_bp.before_request
def require_facilities():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    if 'MGR' not in session.get('user_role', '') and 'ADMIN' not in session.get('user_role', ''):
        flash('Acesso restrito ao registro de incidentes.', 'danger')
        return redirect(url_for('dashboard.index'))

@incidents_bp.route('/')
def index():
    all_incidents = Incident.query.order_by(Incident.infraction_time.desc()).all()
    return render_template('incidents/index.html', incidents=all_incidents)

@incidents_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        vehicle_id = request.form['vehicle_id']
        infraction_time_str = request.form['infraction_time']
        amount = float(request.form['amount'])
        description = request.form['description']
        
        # Converte para UTC (Assumindo BRT -3 do input)
        infraction_time = datetime.fromisoformat(infraction_time_str).replace(tzinfo=timezone(timedelta(hours=-3))).astimezone(timezone.utc)
        
        # Busca o motorista responsável via cruzamento de horário
        # A reserva deve conter o tempo do incidente
        responsible_res = Reservation.query.filter(
            Reservation.vehicle_id == vehicle_id,
            Reservation.start_time <= infraction_time,
            Reservation.end_time >= infraction_time,
            Reservation.status == 'COMPLETED' # Geralmente multas aparecem após o uso
        ).first()
        
        driver_id = responsible_res.driver_id if responsible_res else None
        
        new_inc = Incident(
            vehicle_id=vehicle_id,
            driver_id=driver_id,
            infraction_time=infraction_time,
            amount=amount,
            description=description,
            status='PENDING'
        )
        
        db.session.add(new_inc)
        db.session.commit()
        
        if driver_id:
            flash(f'Incidente registrado e associado automaticamente a {responsible_res.driver.full_name}.', 'success')
        else:
            flash('Incidente registrado, mas nenhum motorista foi encontrado para este horário/veículo. Verifique manualmente.', 'warning')
            
        return redirect(url_for('incidents.index'))

    vehicles = Vehicle.query.all()
    return render_template('incidents/register.html', vehicles=vehicles)

@incidents_bp.route('/status/<uuid:inc_id>', methods=['POST'])
def update_status(inc_id):
    inc = Incident.query.get_or_404(inc_id)
    inc.status = request.form.get('status')
    db.session.commit()
    flash('Status do incidente atualizado.', 'info')
    return redirect(url_for('incidents.index'))

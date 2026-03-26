from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Vehicle, Reservation, CheckIn, CheckOut, VehicleStatus, DriverStatus, ReservationStatus
from datetime import datetime, timezone, timedelta
import uuid

reservations_bp = Blueprint('reservations', __name__, url_prefix='/reservations')

@reservations_bp.before_request
def require_login():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

@reservations_bp.route('/')
def index():
    user_id = session.get('user_id')
    user_role = session.get('user_role', '')
    
    if 'Administrador' in user_role:
        my_reservations = Reservation.query.order_by(Reservation.start_time.desc()).all()
    elif 'Facilities' in user_role:
        user = User.query.get(user_id)
        my_reservations = Reservation.query.filter_by(unit_id=user.unit_id).order_by(Reservation.start_time.desc()).all()
    else:
        my_reservations = Reservation.query.filter_by(driver_id=user_id).order_by(Reservation.start_time.desc()).all()
        
    return render_template('reservations/index.html', reservations=my_reservations)

@reservations_bp.route('/create', methods=['GET', 'POST'])
def create():
    user = User.query.get(session.get('user_id'))
    if user.driver_status != DriverStatus.APPROVED:
        flash('Você precisa ter o status de MOTORISTA aprovado para realizar reservas.', 'danger')
        return redirect(url_for('reservations.index'))

    if request.method == 'POST':
        vehicle_id = request.form.get('vehicle_id')
        start_time_str = request.form.get('start_time')
        end_time_str = request.form.get('end_time')
        
        # Converte para UTC (Assumindo que o input vem em local time BRT/SP -3)
        # O ideal é o front-end enviar em ISO UTC, mas aqui faremos o parse manual simples
        start_time = datetime.fromisoformat(start_time_str).replace(tzinfo=timezone(timedelta(hours=-3))).astimezone(timezone.utc)
        end_time = datetime.fromisoformat(end_time_str).replace(tzinfo=timezone(timedelta(hours=-3))).astimezone(timezone.utc)
        
        # Validação de conflito de horário
        conflict = Reservation.query.filter(
            Reservation.vehicle_id == vehicle_id,
            Reservation.status == ReservationStatus.SCHEDULED,
            Reservation.start_time < end_time,
            Reservation.end_time > start_time
        ).first()
        
        if conflict:
            flash('Este veículo já possui uma reserva para o horário selecionado.', 'danger')
            return redirect(url_for('reservations.create'))

        new_res = Reservation(
            driver_id=user.id,
            vehicle_id=vehicle_id,
            start_time=start_time,
            end_time=end_time,
            status=ReservationStatus.SCHEDULED,
            unit_id=user.unit_id
        )
        db.session.add(new_res)
        db.session.commit()
        flash('Reserva agendada com sucesso!', 'success')
        return redirect(url_for('reservations.index'))

    available_vehicles = Vehicle.query.filter_by(status=VehicleStatus.AVAILABLE, unit_id=user.unit_id).all()
    return render_template('reservations/create.html', vehicles=available_vehicles)

@reservations_bp.route('/check-in/<uuid:res_id>', methods=['GET', 'POST'])
def check_in(res_id):
    reservation = Reservation.query.get_or_404(res_id)
    if reservation.status != ReservationStatus.SCHEDULED:
        flash('Esta reserva não permite check-in.', 'warning')
        return redirect(url_for('reservations.index'))

    if request.method == 'POST':
        ci = CheckIn(
            reservation_id=reservation.id,
            initial_mileage=int(request.form['initial_mileage']),
            initial_fuel_level=float(request.form['fuel_level']),
            damage_notes=request.form.get('damage_notes'),
            liability_term_accepted=True if request.form.get('accept_term') else False
        )
        reservation.status = ReservationStatus.IN_PROGRESS
        reservation.vehicle.status = VehicleStatus.IN_USE
        reservation.vehicle.current_mileage = ci.initial_mileage
        
        db.session.add(ci)
        db.session.commit()
        flash('Check-in realizado! Boa viagem.', 'success')
        return redirect(url_for('reservations.index'))

    return render_template('reservations/check_in.html', reservation=reservation)

@reservations_bp.route('/check-out/<uuid:res_id>', methods=['GET', 'POST'])
def check_out(res_id):
    reservation = Reservation.query.get_or_404(res_id)
    if reservation.status != ReservationStatus.IN_PROGRESS:
        flash('Esta reserva não está em uso.', 'warning')
        return redirect(url_for('reservations.index'))

    if request.method == 'POST':
        co = CheckOut(
            reservation_id=reservation.id,
            final_mileage=int(request.form['final_mileage']),
            final_fuel_level=float(request.form['fuel_level']),
            new_damage_notes=request.form.get('new_damage_notes'),
            fuel_cost=float(request.form.get('fuel_cost', 0.0)),
            toll_cost=float(request.form.get('toll_cost', 0.0))
        )
        reservation.status = ReservationStatus.COMPLETED
        reservation.vehicle.status = VehicleStatus.AVAILABLE
        reservation.vehicle.current_mileage = co.final_mileage
        
        db.session.add(co)
        db.session.commit()
        flash('Check-out concluído! Veículo liberado.', 'success')
        return redirect(url_for('reservations.index'))

    return render_template('reservations/check_out.html', reservation=reservation)

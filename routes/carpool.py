from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from models import db, User, Reservation, CarpoolRequest, VehicleStatus
from datetime import datetime, timezone
import uuid

carpool_bp = Blueprint('carpool', __name__, url_prefix='/carpool')

@carpool_bp.before_request
def require_login():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))

@carpool_bp.route('/find')
def find_rides():
    now = datetime.now(timezone.utc)
    # Busca reservas futuras que ainda tenham espaço
    # A lógica de espaço: vehicle.passenger_capacity - count(approved_carpools)
    # Para simplificar na query, pegamos as reservas SCHEDULED ou IN_USE
    active_reservations = Reservation.query.filter(
        Reservation.end_time > now,
        Reservation.status.in_(['SCHEDULED', 'IN_USE'])
    ).all()
    
    rides = []
    for res in active_reservations:
        approved_count = CarpoolRequest.query.filter_by(reservation_id=res.id, status='APPROVED').count()
        available_seats = res.vehicle.passenger_capacity - approved_count
        if available_seats > 0:
            rides.append({
                'res': res,
                'seats': available_seats
            })
            
    return render_template('carpool/find.html', rides=rides)

@carpool_bp.route('/request/<uuid:res_id>', methods=['POST'])
def request_ride(res_id):
    user_id = session.get('user_id')
    res = Reservation.query.get_or_404(res_id)
    
    if str(res.driver_id) == user_id:
        flash('Você é o motorista desta viagem.', 'info')
        return redirect(url_for('carpool.find_rides'))
        
    existing = CarpoolRequest.query.filter_by(reservation_id=res_id, passenger_id=user_id).first()
    if existing:
        flash('Você já solicitou carona para esta viagem.', 'warning')
        return redirect(url_for('carpool.find_rides'))

    new_req = CarpoolRequest(
        reservation_id=res.id,
        passenger_id=user_id,
        status='PENDING'
    )
    db.session.add(new_req)
    db.session.commit()
    flash('Solicitação de carona enviada ao motorista!', 'success')
    return redirect(url_for('carpool.find_rides'))

@carpool_bp.route('/my-requests')
def my_requests():
    user_id = session.get('user_id')
    # Pedidos que EU fiz
    as_passenger = CarpoolRequest.query.filter_by(passenger_id=user_id).all()
    
    # Pedidos feitos para minhas viagens (se eu for motorista)
    my_reservations = Reservation.query.filter_by(driver_id=user_id).all()
    res_ids = [r.id for r in my_reservations]
    as_driver = CarpoolRequest.query.filter(CarpoolRequest.reservation_id.in_(res_ids)).all() if res_ids else []
    
    user = User.query.get(user_id)
    return render_template('carpool/my_requests.html', as_passenger=as_passenger, as_driver=as_driver, user=user)

@carpool_bp.route('/approve/<uuid:req_id>', methods=['POST'])
def approve_request(req_id):
    req = CarpoolRequest.query.get_or_404(req_id)
    # Verifica se quem está aprovando é o motorista da reserva
    if str(req.reservation.driver_id) != session.get('user_id'):
        flash('Apenas o motorista pode aprovar caronas.', 'danger')
        return redirect(url_for('carpool.my_requests'))
        
    req.status = 'APPROVED'
    db.session.commit()
    flash(f'Carona para {req.passenger.full_name} aprovada!', 'success')
    return redirect(url_for('carpool.my_requests'))

@carpool_bp.route('/reject/<uuid:req_id>', methods=['POST'])
def reject_request(req_id):
    req = CarpoolRequest.query.get_or_404(req_id)
    if str(req.reservation.driver_id) != session.get('user_id'):
        flash('Acesso negado.', 'danger')
        return redirect(url_for('carpool.my_requests'))
        
    req.status = 'REJECTED'
    db.session.commit()
    flash('Solicitação de carona recusada.', 'info')
    return redirect(url_for('carpool.my_requests'))

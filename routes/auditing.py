from flask import Blueprint, render_template, request, redirect, url_for, flash, session, Response
from models import db, Reservation, Vehicle, User, Incident
from datetime import datetime, timezone, timedelta
import csv
from io import StringIO

auditing_bp = Blueprint('auditing', __name__, url_prefix='/auditing')

@auditing_bp.before_request
def require_audit():
    if 'user_id' not in session:
        return redirect(url_for('auth.login'))
    user_role = session.get('user_role', '')
    if 'ADMIN' not in user_role and 'MGR' not in user_role:
        flash('Acesso restrito a Auditores e Administradores.', 'danger')
        return redirect(url_for('dashboard.index'))

@auditing_bp.route('/', methods=['GET', 'POST'])
def index():
    start_date_str = request.form.get('start_date') if request.method == 'POST' else request.args.get('start_date')
    end_date_str = request.form.get('end_date') if request.method == 'POST' else request.args.get('end_date')

    # Default: Ultimos 30 dias
    now = datetime.now(timezone.utc)
    start_date = now - timedelta(days=30)
    end_date = now

    if start_date_str and end_date_str:
        start_date = datetime.fromisoformat(start_date_str).replace(tzinfo=timezone(timedelta(hours=-3))).astimezone(timezone.utc)
        end_date = datetime.fromisoformat(end_date_str).replace(tzinfo=timezone(timedelta(hours=-3))).astimezone(timezone.utc)

    query = Reservation.query.filter(
        Reservation.start_time >= start_date,
        Reservation.end_time <= end_date
    ).order_by(Reservation.start_time.desc())
    
    reservations = query.all()
    
    if request.args.get('export') == 'csv':
        return export_csv(reservations)

    return render_template(
        'auditing/index.html', 
        reservations=reservations, 
        start_date=start_date.astimezone(timezone(timedelta(hours=-3))).strftime('%Y-%m-%dT%H:%M'), 
        end_date=end_date.astimezone(timezone(timedelta(hours=-3))).strftime('%Y-%m-%dT%H:%M')
    )

def export_csv(reservations):
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(['ID_Reserva', 'Motorista', 'Placa_Veiculo', 'Inicio(UTC)', 'Fim(UTC)', 'Status', 'Multas_Atreladas'])

    for res in reservations:
        incidents_count = Incident.query.filter_by(driver_id=res.driver_id, vehicle_id=res.vehicle_id).filter(
            Incident.infraction_time >= res.start_time,
            Incident.infraction_time <= res.end_time
        ).count()
        
        cw.writerow([
            res.id,
            res.driver.full_name,
            res.vehicle.license_plate,
            res.start_time.strftime('%Y-%m-%d %H:%M:%S'),
            res.end_time.strftime('%Y-%m-%d %H:%M:%S'),
            res.status,
            incidents_count
        ])

    output = si.getvalue()
    si.close()

    return Response(
        output,
        mimetype="text/csv",
        headers={"Content-disposition": f"attachment; filename=auditoria_frota_{datetime.now().strftime('%Y%m%d%H%M')}.csv"}
    )

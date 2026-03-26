from apscheduler.schedulers.background import BackgroundScheduler
from models import db, Reservation, Vehicle, User
from datetime import datetime, timezone, timedelta
from utils.notifications import notify_booking_timeout, notify_facilities_daily_alert
import logging

logger = logging.getLogger(__name__)

def check_abandoned_reservations(app):
    """ Cancela reservas que não tiveram check-in após 30 mins do início. """
    with app.app_context():
        now = datetime.now(timezone.utc)
        
        abandoned = Reservation.query.filter(
            Reservation.status == 'SCHEDULED',
            Reservation.start_time <= now - timedelta(minutes=30)
        ).all()
        
        for res in abandoned:
            res.status = 'CANCELLED'
            notify_booking_timeout(res.driver.full_name, res.vehicle.license_plate, str(res.id))
            logger.info(f"Reservation {res.id} cancelled due to timeout.")
            
        if abandoned:
            db.session.commit()

def generate_daily_report(app):
    """ Varre CNHs e IPVAs próximos do vencimento às 08:00 """
    with app.app_context():
        now = datetime.now(timezone.utc).date()
        
        maint = Vehicle.query.filter(Vehicle.next_maintenance_date <= now + timedelta(days=15)).count()
        cnh = User.query.filter(User.license_expiry_date <= now + timedelta(days=30), User.driver_status == 'APPROVED').count()
        tax = Vehicle.query.filter((Vehicle.tax_expiry <= now + timedelta(days=30)) | (Vehicle.legal_license_expiry <= now + timedelta(days=30))).count()
        
        if maint > 0 or cnh > 0 or tax > 0:
            notify_facilities_daily_alert({'maintenance': maint, 'cnh': cnh, 'tax': tax})
            logger.info("Daily summary sent to facilities.")

def init_scheduler(app):
    scheduler = BackgroundScheduler()
    # Verifica abandonos a cada 15 minutos
    scheduler.add_job(func=check_abandoned_reservations, args=[app], trigger="interval", minutes=15, id="check_abandonment")
    # Envia resumo diário às 08:00 da manhã
    scheduler.add_job(func=generate_daily_report, args=[app], trigger="cron", hour=8, minute=0, id="daily_report")
    
    scheduler.start()
    logger.info("AeroCar Background Scheduler started.")

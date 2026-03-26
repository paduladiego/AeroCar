import logging
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

logger = logging.getLogger(__name__)

def send_email(to_email, subject, body, html_body=None):
    """
    Despacho real de e-mail via SMTP (Gmail/Standard) configurado no .env.
    """
    mail_server = os.getenv('MAIL_SERVER')
    mail_port = int(os.getenv('MAIL_PORT', 587))
    mail_user = os.getenv('MAIL_USERNAME')
    mail_pass = os.getenv('MAIL_PASSWORD')
    mail_sender = os.getenv('MAIL_DEFAULT_SENDER', mail_user)
    use_tls = os.getenv('MAIL_USE_TLS', 'True') == 'True'

    if not mail_user or not mail_pass:
        logger.warning(f"[EMAIL MOCK] SMTP não configurado. Simulando envio para {to_email}")
        logger.info(f"Assunto: {subject}\nCorpo: {body}")
        return True

    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = mail_sender
        msg['To'] = to_email

        # Adiciona versão texto simples
        msg.attach(MIMEText(body, 'plain'))
        
        # Adiciona versão HTML se fornecida
        if html_body:
            msg.attach(MIMEText(html_body, 'html'))

        with smtplib.SMTP(mail_server, mail_port) as server:
            if use_tls:
                server.starttls()
            server.login(mail_user, mail_pass)
            server.send_message(msg)
            
        logger.info(f"✅ E-mail enviado com sucesso para {to_email}")
        return True
    except Exception as e:
        logger.error(f"❌ Falha ao enviar e-mail para {to_email}: {e}")
        return False

def notify_booking_timeout(driver_name, vehicle_plate, reservation_id):
    subject = "⚠️ AeroCar: Reserva Cancelada por Abandono"
    body = f"Olá {driver_name},\n\nSua reserva ({reservation_id}) no veículo {vehicle_plate} foi cancelada automaticamente pois o check-in não foi realizado após 30 minutos toleráveis da data agendada.\n\nPor favor, evite agendar veículos se não for utilizá-los para não onerar recursos corporativos."
    send_email("facilities@aerocorp.mock", subject, body)

def notify_facilities_daily_alert(alerts_dict):
    subject = "📊 AeroCar: Resumo Diário de Frota (Facilities)"
    body = f"Resumo automático matinal:\n- {alerts_dict.get('maintenance')} veículos precisam de revisão urgente.\n- {alerts_dict.get('cnh')} CNHs de motoristas vencem em breve.\n- {alerts_dict.get('tax')} Pendências de documentação (IPVA/Licen.)."
    send_email("facilities.manager@aerocorp.mock", subject, body)

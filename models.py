from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import UUID, JSONB
import uuid
from datetime import datetime, timezone

db = SQLAlchemy()

# -------------------------------------------------------------------
# Matriz de Acessos (Aero Ecosystem Níveis 1 a 5)
# -------------------------------------------------------------------
class UserRole:
    USER_L1 = 'Usuário (Passageiro)'
    OPERATIONAL_L2 = 'Motorista (Operacional)'
    LOCAL_MGR_L3 = 'Facilities (Gestor Local)'
    AUDITOR_L4 = 'Auditoria (Consultivo)'
    ADMIN_L5 = 'Administrador (L5)'

class AccountStatus:
    ACTIVE = 'Ativo'
    BLOCKED = 'Bloqueado'
    DELETED = 'Deletado'

class DriverStatus:
    NONE = 'Não solicitado'
    PENDING = 'Aguardando Aprovação'
    APPROVED = 'Aprovado'
    REJECTED = 'Rejeitado'
    BLOCKED = 'Suspenso'

class VehicleStatus:
    AVAILABLE = 'Disponível'
    MAINTENANCE = 'Em Manutenção'
    CLEANING = 'Em Limpeza'
    RESERVED_SPECIAL = 'Reserva Especial'
    IN_USE = 'Em Uso'

class OwnershipType:
    RENTED = 'Alugado'
    OWNED = 'Próprio'

class ReservationStatus:
    SCHEDULED = 'Agendada'
    IN_PROGRESS = 'Em Andamento'
    COMPLETED = 'Concluída'
    CANCELLED = 'Cancelada'
    ABANDONED = 'Não Compareceu'

# -------------------------------------------------------------------
# ORM Models
# -------------------------------------------------------------------
class Unit(db.Model):
    __tablename__ = 'units'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = db.Column(db.String(255), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class User(db.Model):
    __tablename__ = 'users'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    _full_name = db.Column('full_name', db.String(255), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=True)
    email = db.Column(db.String(255), unique=True, nullable=False)
    _phone = db.Column('phone', db.String(255), nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)
    role = db.Column(db.String(50), nullable=False, default=UserRole.USER_L1)
    driver_status = db.Column(db.String(50), default=DriverStatus.NONE)
    account_status = db.Column(db.String(50), default=AccountStatus.ACTIVE)
    
    @property
    def full_name(self):
        from utils.security import decrypt_data
        return decrypt_data(self._full_name)
    
    @full_name.setter
    def full_name(self, value):
        from utils.security import encrypt_data
        self._full_name = encrypt_data(value)

    @property
    def phone(self):
        from utils.security import decrypt_data
        return decrypt_data(self._phone)
    
    @phone.setter
    def phone(self, value):
        from utils.security import encrypt_data
        self._phone = encrypt_data(value)

    unit_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.units.id'), nullable=True)
    unit = db.relationship('Unit', backref='users')
    
    _license_number = db.Column('license_number', db.String(255), nullable=True)
    
    @property
    def license_number(self):
        from utils.security import decrypt_data
        return decrypt_data(self._license_number)
    
    @license_number.setter
    def license_number(self, value):
        from utils.security import encrypt_data
        self._license_number = encrypt_data(value)
    
    license_expiry_date = db.Column(db.Date, nullable=True)
    license_photo_uri = db.Column(db.String(1024), nullable=True)
    
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class Vehicle(db.Model):
    __tablename__ = 'vehicles'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    license_plate = db.Column(db.String(20), unique=True, nullable=False)
    brand = db.Column(db.String(100), nullable=False)
    model = db.Column(db.String(100), nullable=False)
    color = db.Column(db.String(50), nullable=False)
    manufacture_year = db.Column(db.Integer, nullable=False)
    passenger_capacity = db.Column(db.Integer, nullable=False)
    status = db.Column(db.String(50), default=VehicleStatus.AVAILABLE)
    ownership_type = db.Column(db.String(50), nullable=False)
    
    unit_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.units.id'), nullable=True)
    unit = db.relationship('Unit', backref='vehicles')
    
    legal_license_expiry = db.Column(db.Date, nullable=True)
    tax_expiry = db.Column(db.Date, nullable=True)
    insurance_expiry = db.Column(db.Date, nullable=True)
    
    renting_return_date = db.Column(db.Date, nullable=True)
    contract_mileage_limit = db.Column(db.Integer, nullable=True)
    
    current_mileage = db.Column(db.Integer, default=0)
    last_maintenance_date = db.Column(db.Date, nullable=True)
    next_maintenance_date = db.Column(db.Date, nullable=True)
    next_maintenance_mileage = db.Column(db.Integer, nullable=True)
    
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class Reservation(db.Model):
    __tablename__ = 'reservations'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    driver_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.users.id'), nullable=False)
    vehicle_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.vehicles.id'), nullable=False)
    start_time = db.Column(db.DateTime(timezone=True), nullable=False)
    end_time = db.Column(db.DateTime(timezone=True), nullable=False)
    status = db.Column(db.String(50), default='SCHEDULED')
    
    driver = db.relationship('User', backref='reservations')
    vehicle = db.relationship('Vehicle', backref='reservations')
    
    unit_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.units.id'), nullable=True)
    unit = db.relationship('Unit', backref='reservations_at_unit')
    
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class CheckIn(db.Model):
    __tablename__ = 'check_ins'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reservation_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.reservations.id'), unique=True, nullable=False)
    initial_mileage = db.Column(db.Integer, nullable=False)
    initial_fuel_level = db.Column(db.Numeric(5,2), nullable=False)
    damage_notes = db.Column(db.Text, nullable=True)
    damage_photo_uris = db.Column(JSONB, nullable=True)
    liability_term_accepted = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    reservation = db.relationship('Reservation', backref=db.backref('check_in', uselist=False))

class CheckOut(db.Model):
    __tablename__ = 'check_outs'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reservation_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.reservations.id'), unique=True, nullable=False)
    final_mileage = db.Column(db.Integer, nullable=False)
    final_fuel_level = db.Column(db.Numeric(5,2), nullable=False)
    new_damage_notes = db.Column(db.Text, nullable=True)
    new_damage_photo_uris = db.Column(JSONB, nullable=True)
    fuel_cost = db.Column(db.Numeric(10,2), default=0.00)
    toll_cost = db.Column(db.Numeric(10,2), default=0.00)
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    
    reservation = db.relationship('Reservation', backref=db.backref('check_out', uselist=False))

class CarpoolRequest(db.Model):
    __tablename__ = 'carpool_requests'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    reservation_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.reservations.id'), nullable=False)
    passenger_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.users.id'), nullable=False)
    status = db.Column(db.String(50), default='PENDING')
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class Incident(db.Model):
    __tablename__ = 'incidents'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    vehicle_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.vehicles.id'), nullable=False)
    driver_id = db.Column(UUID(as_uuid=True), db.ForeignKey('aerocar.users.id'), nullable=True)
    infraction_time = db.Column(db.DateTime(timezone=True), nullable=False)
    description = db.Column(db.Text, nullable=False)
    amount = db.Column(db.Numeric(10,2), nullable=False)
    status = db.Column(db.String(50), default='PENDING')
    created_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

class SystemSetting(db.Model):
    __tablename__ = 'system_settings'
    __table_args__ = {'schema': 'aerocar'}
    
    id = db.Column(db.Integer, primary_key=True)
    key = db.Column(db.String(100), unique=True, nullable=False)
    value = db.Column(JSONB, nullable=True)
    updated_at = db.Column(db.DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

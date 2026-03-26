import os
import sys

# Ajuste de caminho para rodar fora da raiz se necessário
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.dirname(current_dir)
os.chdir(project_root)
sys.path.append(project_root)

from app import create_app
from models import db, User, Vehicle, Reservation, UserRole, AccountStatus, DriverStatus, VehicleStatus, OwnershipType, ReservationStatus
from sqlalchemy import text

app = create_app()

def migrate():
    with app.app_context():
        print("Iniciando migração de dados para Português...")
        
        # Mapeamentos Legado -> Novo
        mappings = {
            'users': {
                'role': {
                    'USER_L1': UserRole.USER_L1,
                    'OPERATIONAL_L2': UserRole.OPERATIONAL_L2,
                    'LOCAL_MGR_L3': UserRole.LOCAL_MGR_L3,
                    'AUDITOR_L4': UserRole.AUDITOR_L4,
                    'ADMIN_L5': UserRole.ADMIN_L5
                },
                'account_status': {
                    'ACTIVE': AccountStatus.ACTIVE,
                    'BLOCKED': AccountStatus.BLOCKED,
                    'DELETED': AccountStatus.DELETED
                },
                'driver_status': {
                    'nao_solicitado': DriverStatus.NONE,
                    'aguardando_aprovacao': DriverStatus.PENDING,
                    'aprovado': DriverStatus.APPROVED,
                    'rejeitado': DriverStatus.REJECTED,
                    'bloqueado': DriverStatus.BLOCKED
                }
            },
            'vehicles': {
                'status': {
                    'AVAILABLE': VehicleStatus.AVAILABLE,
                    'MAINTENANCE': VehicleStatus.MAINTENANCE,
                    'CLEANING': VehicleStatus.CLEANING,
                    'RESERVED_SPECIAL': VehicleStatus.RESERVED_SPECIAL,
                    'IN_USE': VehicleStatus.IN_USE
                },
                'ownership_type': {
                    'RENTED': OwnershipType.RENTED,
                    'OWNED': OwnershipType.OWNED
                }
            },
            'reservations': {
                'status': {
                    'SCHEDULED': ReservationStatus.SCHEDULED,
                    'IN_PROGRESS': ReservationStatus.IN_PROGRESS,
                    'COMPLETED': ReservationStatus.COMPLETED,
                    'CANCELLED': ReservationStatus.CANCELLED,
                    'ABANDONED': ReservationStatus.ABANDONED
                }
            }
        }

        # Atualização de Usuários
        for col, map_data in mappings['users'].items():
            for old, new in map_data.items():
                db.session.execute(text(f"UPDATE aerocar.users SET {col} = :new WHERE {col} = :old"), {'new': new, 'old': old})
        
        # Atualização de Veículos
        for col, map_data in mappings['vehicles'].items():
            for old, new in map_data.items():
                db.session.execute(text(f"UPDATE aerocar.vehicles SET {col} = :new WHERE {col} = :old"), {'new': new, 'old': old})

        # Atualização de Reservas
        for col, map_data in mappings['reservations'].items():
            for old, new in map_data.items():
                db.session.execute(text(f"UPDATE aerocar.reservations SET {col} = :new WHERE {col} = :old"), {'new': new, 'old': old})

        db.session.commit()
        print("Migração concluída com sucesso!")

if __name__ == "__main__":
    migrate()

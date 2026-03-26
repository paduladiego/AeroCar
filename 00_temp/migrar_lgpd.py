import sys
import os

# Garante que o Python encontre o app.py e o .env na raiz (uma pasta acima desta)
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.getcwd())

from app import create_app
from models import db, User
from sqlalchemy import text

app = create_app()
with app.app_context():
    print(f"🚀 Iniciando migração LGPD em: {os.getcwd()}")
    try:
        # 1. Ajusta o tamanho das colunas no Postgres
        sql = """
        ALTER TABLE aerocar.users ALTER COLUMN full_name TYPE VARCHAR(255);
        ALTER TABLE aerocar.users ALTER COLUMN phone TYPE VARCHAR(255);
        ALTER TABLE aerocar.users ALTER COLUMN license_number TYPE VARCHAR(255);
        """
        db.session.execute(text(sql))
        db.session.commit()
        print("✅ Colunas do banco atualizadas para suportar criptografia.")

        # 2. Criptografa dados legados
        users = User.query.all()
        count = 0
        from utils.security import encrypt_data

        for u in users:
            updated = False
            # Campos processados via model properties (full_name, phone)
            if u._full_name and not u._full_name.startswith('gAAAAA'):
                u.full_name = u._full_name 
                updated = True
            if u._phone and not u._phone.startswith('gAAAAA'):
                u.phone = u._phone
                updated = True
            
            # Campo ainda manual no model (license_number)
            if u.license_number and not u.license_number.startswith('gAAAAA'):
                u.license_number = encrypt_data(u.license_number)
                updated = True
            
            if updated:
                count += 1
        
        db.session.commit()
        print(f"✅ Migração concluída: {count} usuários atualizados de {len(users)} totais.")

    except Exception as e:
        print(f"❌ Erro na migração: {e}")
        db.session.rollback()

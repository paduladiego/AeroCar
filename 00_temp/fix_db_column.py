import sys
import os
from sqlalchemy import text

# Sincroniza o diretório de trabalho para a raiz do projeto (Pai desta pasta)
root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root_dir)
sys.path.append(root_dir)

# Agora as importações da raiz devem funcionar corretamente
from app import create_app
from models import db

def run_fix():
    print(f"--- Iniciando Reparo de Banco [Raiz: {root_dir}] ---")
    app = create_app()
    
    with app.app_context():
        try:
            # Comando SQL direto para PostgreSQL para injetar a coluna account_status
            query = text("ALTER TABLE aerocar.users ADD COLUMN IF NOT EXISTS account_status VARCHAR(20) DEFAULT 'ACTIVE' NOT NULL")
            db.session.execute(query)
            db.session.commit()
            print(">>> SUCESSO: Coluna 'account_status' injetada ou já presente.")
            
            # Verificação básica
            db.session.execute(text("SELECT account_status FROM aerocar.users LIMIT 1")).fetchone()
            print(">>> SUCESSO: Banco de dados respondendo corretamente.")
            
        except Exception as e:
            print(f"!!! ERRO CRÍTICO: {e}")
            db.session.rollback()

if __name__ == "__main__":
    run_fix()

import os
from cryptography.fernet import Fernet
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from werkzeug.security import check_password_hash as pbkdf2_check

# -------------------------------------------------------------------
# Configurações Iniciais e Chaves
# -------------------------------------------------------------------
FERNET_KEY = os.getenv('FERNET_KEY')
PEPPER_KEY = os.getenv('PEPPER_KEY', 'DEFAULT_PEPPER_AEROCAR_123')

# Parâmetros exatos Argon2id pelo ecossistema Aero
ARGON_TIME_COST = int(os.getenv('ARGON2_TIME_COST', 3))
ARGON_MEMORY_COST = int(os.getenv('ARGON2_MEMORY_COST', 65536))
ARGON_PARALLELISM = int(os.getenv('ARGON2_PARALLELISM', 4))

# Hash configurável
ph = PasswordHasher(
    time_cost=ARGON_TIME_COST,
    memory_cost=ARGON_MEMORY_COST,
    parallelism=ARGON_PARALLELISM
)

# Inicializa o cipher suite para criptografia em repouso
cipher_suite = None
if FERNET_KEY and len(FERNET_KEY) > 10:
    try:
        cipher_suite = Fernet(FERNET_KEY.encode('utf-8'))
    except Exception as e:
        print(f"Erro ao inicializar Fernet: {e}")

# -------------------------------------------------------------------
# Segurança de Senhas (LGPD) - Argon2 + Pepper
# -------------------------------------------------------------------
def generate_password_hash(password: str) -> str:
    """Gera um hash Argon2 estruturado explícito para a senha fornecida, adicionando o Pepper secreto."""
    peppered_password = f"{password}{PEPPER_KEY}"
    return ph.hash(peppered_password)

def check_password_hash(pwhash: str, password: str) -> bool:
    """Verifica se a senha pepperizada bate com o hash Argon2 ou pbkdf2."""
    peppered_password = f"{password}{PEPPER_KEY}"
    
    # Fallback silencioso (para logins antigos criados no bootstrap via werkzeug sem pepper)
    if pwhash and pwhash.startswith('pbkdf2:'):
        return pbkdf2_check(pwhash, password)
        
    try:
        return ph.verify(pwhash, peppered_password)
    except VerifyMismatchError:
        return False
    except Exception:
        return False

# -------------------------------------------------------------------
# Criptografia de Dados Pessoais (LGPD) - Fernet
# -------------------------------------------------------------------
def encrypt_data(data: str) -> str:
    """Criptografa o dado em repouso usando AES (Fernet)."""
    if not cipher_suite or not data:
        return data
    return cipher_suite.encrypt(data.encode('utf-8')).decode('utf-8')

def decrypt_data(encrypted_data: str) -> str:
    """Descriptografa o dado criptografado devolvendo a string original."""
    if not cipher_suite or not encrypted_data:
        return encrypted_data
    
    # Se a string não parece estar criptografada no formato Fernet, devolve puro
    if not encrypted_data.startswith('gAAAAA'):
        return encrypted_data
        
    try:
        return cipher_suite.decrypt(encrypted_data.encode('utf-8')).decode('utf-8')
    except Exception:
        # Se falhar (chave alterada, formato corrompido), devolve o dado original
        return encrypted_data

# AeroCar Module - Task List

## 1. Project / Infrastructure Setup
- [x] Criar `docker-compose.yml` (PostgreSQL + Flask).
- [x] Criar `Dockerfile` (Python).
- [x] Criar `requirements.txt` com as dependências necessárias.
- [x] Criar arquivo `.env` para gestão de conexões e segredos.
- [x] Configurar aplicação Flask base (`app.py`) e diretórios padrão (`routes/`, `utils/`, `templates/`).

## 2. Database & ORM
- [x] Inicializar extensões `Flask-SQLAlchemy` e `Flask-Migrate` no `models.py`.
- [x] Refletir modelagem relacional completa e enums de permissionamento (Níveis 1 a 5 da SKILL).
- [ ] Gerar scripts de migração iniciais e instanciar banco de dados.

## 3. API Blueprints & Routing
- [ ] Implementar rotas em `routes/facilities.py` (Aprovação de motorista).
- [ ] Implementar rotas em `routes/reservations.py` (Reserva, Check-in, Check-out).
- [ ] Implementar rotas em `routes/carpool.py` (Ride request).
- [ ] Implementar rotas em `routes/incidents.py` (Multas).

## 4. Background Tasks & Business Logic
- [ ] Restringir queries temporais a strict UTC `datetime.now(timezone.utc)`.
- [ ] Job `APScheduler` para tolerância de abandono de reservas.
- [ ] Criar arquivo `utils/security.py` para URLs seguras Boto3/S3.

## 5. Testing & Verification
- [ ] Testar subida dos containers com Docker.
- [ ] Testar API endpoints primários.

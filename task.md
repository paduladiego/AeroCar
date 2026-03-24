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
- [x] Gerar scripts de migração iniciais e instanciar banco de dados.
    - [x] docker compose up --build -d
    - [x] docker compose exec db psql -U aerocar_user -d aerocar_db -c "CREATE SCHEMA IF NOT EXISTS aerocar;"
    - [x] docker compose exec web flask db init
    - [x] docker compose exec web flask db migrate -m "initial_aero_schema"
    - [x] docker compose exec web flask db upgrade
- [x] Configurar injeção de variáveis globais (`APP_VERSION`, `APP_ENV`) no `app.py`.
- [x] Criar entidade `Unit` (Unidade/Filial) para segregação de dados.
- [x] Criar entidade `User` atrelada à `Unit` com status de Motorista (Campos: CNH, Validade CNH, URL Foto CNH, Status de Aprovação).
- [x] Criar entidade `Vehicle` (Campos: Placa, Modelo, Vagas, Tipo [Próprio ou Alugado]).
- [x] Criar entidades de fluxo: `Reservation`, `Incident` (Multas cruzadas com o condutor do horário), `Carpool` (Caronas).
- [x] Gerar scripts de migração iniciais e aplicar (`flask db upgrade`).

## 3. API Blueprints & Routing
- [x] Implementar `routes/auth.py` (Autenticação e Perfis).
- [x] Implementar `routes/dashboard.py` (Painel gerencial com Alertas de Manutenção, CNHs vencendo e IPVA/KM).
- [x] Implementar `routes/facilities.py` (CRUD completo):
  - [x] Aprovação/Recusa de cadastro de Motoristas.
  - [x] Gestão de Veículos (Status dinâmico: Disponível, Em Uso, Bloqueado para Manutenção, Limpeza ou Evento VIP).

- [x] Implementar `routes/reservations.py`:
  - [x] Reservas por Data/Hora.
  - [x] Check-in/Check-out (Formulário rigoroso: KM, Combustível, Avarias, Upload de Fotos e Termo de Responsabilidade).

- [x] Implementar `routes/carpool.py` (Solicitação de carona baseada na origem/destino, abatendo o limite de vagas do carro, com notificação ao Motorista).

- [x] Implementar `routes/incidents.py` (Registro de multas e associação automática via Timestamp da reserva).

- [x] Implementar `routes/auditing.py` (Perfil Leitura: Exportação de relatórios em CSV/PDF de histórico de frota filtrado por data).

## 4. Frontend & Padronização Visual (Jinja2)
- [x] Criar `templates/base.html` com navegação global.
- [x] Implementar rodapé visual fixo (canto inferior direito) com Data/Hora (JS), `{{ config.APP_VERSION }}` e `{{ config.APP_ENV }}`.
- [x] Criar views para Dashboard de Facilities e interfaces limpas para aprovação de Motoristas e submissão de Check-lists.

## 5. Background Tasks & Utilities
- [x] Restringir queries temporais a `datetime.now(timezone.utc)`.
- [x] Criar `utils/security.py` para gestão isolada de uploads sensíveis (Fotos de CNH, Avarias).
- [x] Criar rotinas automatizadas (Scheduler/Cronjobs):
  - [x] Cancelamento automático de reserva por abandono (timeout).
  - [x] Varredura diária de alertas: CNHs a vencer, IPVA/Licenciamento próximos e limites de KM de locadoras.
- [x] Criar `utils/notifications.py` (Envio de e-mails para validação de caronas, atrasos na devolução e alertas do sistema).

## 6. CLI Setup & Testing
- [x] Comando CLI (`flask bootstrap`) para instanciar a primeira Unidade e o usuário Admin global.
- [/] Testar fluxo E2E: Cadastro Passageiro -> Envio de CNH -> Aprovação Facilities -> Reserva Motorista -> Pedido de Carona -> Check-in -> Check-out.

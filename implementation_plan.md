# AeroCar Module Implementation Plan

This plan details the technical approach to implementing the AeroCar module for the Aero ecosystem, using Python/Flask, PostgreSQL, and Docker.

## User Review Required
> [!IMPORTANT]
> - **Tratar regras de negócio em Background:** Para a tolerância de 30 minutos na reserva ("Abandono"), propus usar o **APScheduler** (integrado no próprio serviço Flask) para simplificar a infraestrutura inicial, em vez de subir um worker robusto como Celery/Redis. Isso está de acordo com a sua visão operacional para a versão 1?
> - **Armazenamento de Documentos:** Para os uploads que envolvem LGPD (Cnh, Avarias), estou assumindo o uso de URIs no banco com preparação para um Bucket S3 através do `boto3`. Acha adequado já prevermos isso na arquitetura inicial da API?

## Proposed Changes

### 1. Infraestrutura
#### [NEW] `docker-compose.yml`
Setup do PostgreSQL (db) e da aplicação Flask (web).
#### [NEW] `Dockerfile`
Imagem Python padrão para Flask, instalando dependências baseadas no arquivo de requisitos.
#### [NEW] `requirements.txt`
Bibliotecas necessárias: `Flask`, `Flask-SQLAlchemy`, `Flask-Migrate`, `psycopg2-binary`, `boto3`, `APScheduler`.

### 2. Base da Aplicação
#### [NEW] `app.py`
Factory pattern do Flask (criação da app, inicialização das instâncias de banco). Configurações de variáveis de ambiente.
#### [NEW] `models.py`
Espelhação completa do script PostgreSQL para modelos ORM do SQLAlchemy (Tabelas e enums de Users, Vehicles, Reservations, Check-ins, Check-outs, CarpoolRequests, Incidents).

### 3. Rotas da API (Blueprints)
#### [NEW] `routes/facilities.py`
Endpoints para aprovação de motoristas e bloqueio de veículos por manutenção.
#### [NEW] `routes/reservations.py`
Criação de reserva (validando `driver_status_APPROVED`), check-in guiado (com validação de lataria e termos) e check-out de viagens.
#### [NEW] `routes/carpool.py`
Solicitação de vaga por outros usuários (User vs Driver) com lógica de notificação interna.
#### [NEW] `routes/incidents.py`
Cadastro de multas interligado por lógica temporal ao ID do condutor.

### 4. Background Tasks
#### [NEW] `utils/scheduler.py`
Job em execução a cada 5 minutos responsável por escanear o status das `Reservations` que estouraram o prazo de recolha de +30 minutos da hora do check-in marcado, mudando seu estado para `ABANDONED`.

## Verification Plan

### Automated Tests
- Testarei via pytest a integridade da inserção de datas forçando o timezone local x UTC para assegurar o design estrito.
- Validaremos a camada de serialização das instâncias ORM.

### Manual Verification
- Iniciaremos todos os contêineres e validarei o schema gerado na DB usando Terminal.
- Demonstraremos o fluxo vital usando `cURL` (criar reserva, esperar 30 mins (mockado) e visualizar o job de abandono entrando em ação em logs).

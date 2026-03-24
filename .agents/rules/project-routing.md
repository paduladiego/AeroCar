---
trigger: always_on
---

# Project Routing and Contextual Rules (AeroCar Evolution)

Este documento define a separação de responsabilidades e as pilhas tecnológicas para o ecossistema AeroCar.

## 1. Identificação de Contexto de Pasta
O Agente deve ajustar seu comportamento técnico com base no diretório de trabalho:
- **Caminho raiz `./`**: Contexto **AeroCar** (Sistema de Gestão de Frota).
- **Ação Obrigatória:** O Agente deve manter o arquivo `INFRASTRUCTURE.md` na raiz detalhando as configurações de deployment e volumes Docker.
- **Arquivos Temporários:** Arquivos temporários ou de uso momentâneo devem ser salvos na pasta `./00_temp/`.

## 2. Contexto: AeroCar (Sistema de Gestão)
**Localização:** Raiz `./`
- **Pilha Tecnológica:** Python 3.12+, Flask, SQLAlchemy (PostgreSQL via Docker / SQLite opcional).
- **Estratégia de Desenvolvimento:**
    - **Modo Agilidade (Sugerido)**: Desenvolvimento ativo, processamento de dados e testes devem ser realizados em um **Ambiente Virtual (venv)** local para maior rapidez.
    - **Modo Release**: O uso de **Docker & Docker Compose** é reservado para as versões finais, estáveis e para o fechamento da aplicação visando publicação em homologação (HML) ou produção (PRD).

## 3. Comunicação e Segurança
- **Criptografia:** Documentos sensíveis (CNH, fotos de vistorias) devem ser tratados via Fernet e armazenados de forma segura (S3/Buckets).
- **Segredos:** Credenciais e chaves nunca devem ser hardcoded; use estritamente o arquivo `.env` na raiz.

## 4. Instruções para o Agente
- Utilize a Skill `@aerocar-architect` para gerenciar a lógica de logística, manutenção e permissões de acesso (L1-L5).
- Garanta que todas as alterações de status de veículos ou reservas gerem logs auditáveis.

## 5. Estrutura de Pastas de Referência
Esta é a disposição oficial dos arquivos para garantir que o Agente opere nos contextos corretos:
.
├── .agents/
│   ├── rules/
│   │   ├── global-constraints.md     # Regras de PEP 8 e Segurança
│   │   └── project-routing.md        # Roteamento de contexto
│   └── skills/
│       └── aerocar-architect/
│           └── SKILL.md              # Skill mestre de logística
├── migrations/                       # Migrações do Banco de Dados
├── routes/                           # Blueprints da API (AeroCar)
├── static/                           # Assets estáticos e uploads locais
├── templates/                        # Templates Jinja2 (Dashboard e Admin)
├── utils/                            # Utilitários (Notificações, Scheduler, Security)
├── app.py                            # Factory da aplicação Flask
├── models.py                         # Modelagem ORM AeroCar
├── INFRASTRUCTURE.md                 # Documentação de Infra Docker
└── .env                              # Segredos e chaves de ambiente
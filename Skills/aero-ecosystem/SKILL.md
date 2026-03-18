---
name: aero-ecosystem-architect
description: Skill de arquitetura obrigatória para desenvolvimento de sistemas da linha Aero (AeroCar, AeroStock, AeroPost). Estabelece o padrão Flask modular, banco de dados PostgreSQL, conteinerização Docker, regras de negócios unificadas e padronização visual.
---

# Diretrizes de Arquitetura e Engenharia - Ecossistema Aero

## 1. Stack Tecnológica Base
- **Back-end:** Python com micro-framework Flask.
- **Frontend:** HTML, CSS, JavaScript.
- **Banco de Dados:** Exclusivamente PostgreSQL (transição do SQLite legada aprovada). Uso de SQLAlchemy e Flask-Migrate (Alembic).
- **Infraestrutura:** Docker.
- **Python virtual environment:** Sempre usar "venv" para instalações e desenvolvimento.

## 2. Conteinerização e Persistência
Todos os novos módulos devem nascer conteinerizados:
- **Dockerfile:** Configurado para produção, com instalação do Python, dependências do Flask e drivers do PostgreSQL (ex: `psycopg2`).
- **docker-compose.yml:** Obrigatório conter no mínimo dois serviços (aplicação web e banco de dados postgres). O serviço do banco de dados deve utilizar volumes nomeados para garantir a persistência das informações.

## 3. Estrutura de Diretórios Padronizada
O código gerado deve respeitar a topologia estabelecida:
- `/routes/`: Controladores de fluxo e roteamento (ex: `auth.py`, `dashboard.py`).
- `/utils/`: Funções auxiliares, formatação e integrações.
- `/templates/`: Camada de visualização utilizando Jinja2.
- `/migrations/`: Diretório de controle de versão do banco de dados.
- `/landing/`: Landing page públicas do projeto.
- `app.py`: Entry point para inicialização do Flask e registro de blueprints.
- `requirements.txt`: Lista de dependências do projeto.
- `.env`: Variáveis de ambiente do projeto.
- `.gitignore`: Arquivo para ignorar arquivos e diretórios do projeto.
- `.dockerignore`: Arquivo para ignorar arquivos e diretórios do projeto.
- `.env.example`: Arquivo de exemplo para variáveis de ambiente do projeto.

## 4. Matriz de Acessos e Regras de Negócio
A arquitetura base utiliza 5 níveis de permissionamento. A IA deve adaptar a nomenclatura ao domínio do sistema (ex: AeroCar, AeroStock), mantendo a lógica hierárquica:
1. **Nível 1 (User):** Visualização e interação restritas aos próprios registros ou veículos.
2. **Nível 2 (Operacional):** Registro ágil de entradas, saídas ou movimentações diárias.
3. **Nível 3 (Gestão Local):** Alocação, controle de pátio ou estoque.
4. **Nível 4 (Gestão Híbrida):** Acesso total às operações de entrada e saída.
5. **Nível 5 (Admin):** Gestão técnica do sistema, parametrização e controle de usuários.

## 5. Variáveis de Ambiente
Toda configuração sensível e string de conexão deve ser isolada em arquivos `.env`, sendo carregada dinamicamente pela aplicação. Omitir dados sensíveis no código. O arquivo `.env` deve obrigatoriamente conter:
- `DATABASE_URL=postgresql://user:pass@host:5432/dbname`
- `APP_ENV=DEV` (ou HML / PRD / DEMO)
- `APP_SUFFIX=-demo` (ou vazio)

## 6. Padronização Visual e Controle de Versão (Padrão Aero)
Todo sistema da família Aero deve compartilhar a assinatura visual de ambiente e versão. A IA deve obrigatoriamente:
- **No arquivo app.py:** Injetar as variáveis de ambiente no config global do Flask para disponibilizá-las no Jinja2:
  `base_version = 'v1.0.0'`
  `app_suffix = os.environ.get('APP_SUFFIX', '')`
  `app.config['APP_VERSION'] = os.environ.get('APP_VERSION', f"{base_version}{app_suffix}")`
  `app.config['APP_ENV'] = os.environ.get('APP_ENV', 'DEV')`

- **No arquivo de template principal (ex: templates/base.html):** Inserir um elemento HTML/CSS fixado no **canto inferior direito da tela**. Este rodapé deve exibir, de forma discreta:
  1. A data e hora atual (processada via JavaScript para respeitar o fuso horário local do usuário).
  2. A versão do sistema renderizada via Jinja2 (`{{ config.APP_VERSION }}`).
  3. O ambiente atual renderizado via Jinja2 (`{{ config.APP_ENV }}`).
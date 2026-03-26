# Diretrizes de Arquitetura e Engenharia - Ecossistema Aero

---
name: aero-ecosystem-architect
description: Skill de arquitetura obrigatória para desenvolvimento de sistemas da linha Aero (AeroCar, AeroStock, AeroPost). Estabelece o padrão Flask modular, banco de dados PostgreSQL, conteinerização Docker, regras de negócios unificadas e padronização visual.
---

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
- `/landing-pages/`: Landing page públicas do projeto, como exemplo site institucional.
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

## 5. Variáveis de Ambiente e Segurança Unificada

Toda configuração sensível, string de conexão e parametrização de hash deve ser isolada em arquivos `.env`, sendo carregada dinamicamente pela aplicação. O arquivo `.env` deve obrigatoriamente seguir o **Padrão de Segurança e Versão Aero**:

```env
# --- Aero Config Core ---
SECRET_KEY=cole_aqui_uma_chave_segura_de_32_caracteres
PEPPER_KEY=cole_aqui_uma_chave_segura_para_o_pepper
FERNET_KEY=cole_aqui_uma_chave_segura_fernet_32_bytes_b64

# Parâmetros Argon2id (Custo de Segurança LGPD)
ARGON2_TIME_COST=3
ARGON2_MEMORY_COST=65536
ARGON2_PARALLELISM=4

# --- Banco de Dados ---
# Para rodar localmente via venv, use o IP 127.0.0.1 ou localhost
# Para rodar via docker-compose, o host deve ser o nome do serviço (ex: 'db')
DATABASE_URL=postgresql+psycopg://user:senha@host:5432/dbname
DATABASE_TYPE=postgres

# Credenciais do PostgreSQL
POSTGRES_USER=user
POSTGRES_PASSWORD=senha
POSTGRES_DB=dbname

# --- Versão e Ambiente ---
APP_VERSION=v1.0.0
APP_ENV=DEV # Opções: DEV (Local), HML (Homologação), PRD (Produção)
APP_SUFFIX=-demo # Sufixo exibido no rodapé
APP_TIMEZONE_OFFSET=-3
```

A IA nunca deve gerar senhas sem utilizar o **Pepper** associado ao algoritmo **Argon2** (instanciando a classe `argon2.PasswordHasher` alimentada pelos custos informados nas variáveis acima).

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

## 7. Padronização de Autenticação e SSO

Toda tela de login de um sistema Aero deve obrigatoriamente conter:
- Campos para **Usuário** e **Senha**.
- Link para **Cadastro** (se habilitado).
- Link para **Esqueci minha Senha**.
- Botão de **Acesso via SSO (Microsoft/Google)** condicionado a uma variável `ENABLE_SSO` no `.env`.

**Regra de Primeiro Acesso SSO:**
Caso o usuário realize o primeiro acesso via SSO, o sistema deve:
1. Criar um registro de usuário usando os dados retornados (E-mail, Nome).
2. Manter o campo `username` (identificador interno) vazio ou temporário.
3. Redirecionar obrigatoriamente para a tela de **Perfil** para que o usuário preencha o identificador corporativo manualmente antes de liberar o acesso total.

## 8. Layout de Configurações Administrativas
Todo painel administrativo de configurações do ecossistema ("Nav Configurações" / Settings) deve possuir:
1. **Estrutura Bifurcada (Sidebar & Content)**:
    - O lado esquerdo deve atuar como um *Menu Vertical de opções em ordem alfabética*, ex: "Controle de Acesso de E-mail", "Gerenciar Unidades", "Gestão de Usuários".
    - O lado direito renderiza dinamicamente as tabelas ou formulários da opção clicada, **sem perder a tela / aba original** entre envios das requisições (Persistência via tab parameter ou sessionStorage).
2. **Pesquisa Dinâmica Generalizada**: Na área de exibição da aba (lado direito), tabelas grandes (ex: Listagem de Usuários) devem obrigatoriamente contar com um input nativo de Filtro/Pesquisa com lógica DOM JavaScript (`keyup`) que filtre o conteúdo vivo do lado direito instantaneamente.
3. **Restrição por Role**: O botão que leva a este painel na NavBar deve aparecer unicamente para `ADMIN`, `AUDITORIA` (Auditores/L4) e `FACILITIES` (Local_Mgmt/L3).

# Infraestrutura e Padrões de Git - AeroCar

Este arquivo contém informações técnicas sobre o ambiente de produção, orquestração de contêineres e as regras de versionamento do projeto AeroCar.

> [!NOTE]
> Para regras específicas da Landing Page (estática), consulte o [INFRASTRUCTURE-LANDING.md](file:///c:/00Projetos/AeroCar/landing/INFRASTRUCTURE-LANDING.md).

Para instruções passo a passo de deployment, consulte o [UPGRADE_MANUAL.md](file:///c:/00Projetos/AeroCar/UPGRADE_MANUAL.md).

## Servidor (VPS) e Arquitetura Docker

Diferente de sistemas legados, o AeroCar opera em uma infraestrutura 100% conteinerizada (Docker) com banco de dados relacional (PostgreSQL) para atender requisitos enterprise.

- **Endereço IP:** `76.13.71.38`
- **Site Principal:** `kran.technology`
- **Site Landing/Demo:** `aerocar.kran.technology`
- **Site-Client-Dexco:** `kran.technology/Dexco/AeroCar`
- **Caminho Landing/Demo:** `/var/www/aerocar-demo`
- **Caminho Client Dexco Produção:** `/var/www/Dexco/AeroCar`
- **Caminho Client Dexco Homologação:** `/var/www/Dexco/hml/AeroCar`
- **Caminho Client Dexco Desenvolvimento:** `/var/www/Dexco/dev/AeroCar`
- **Nginx Config (Dexco):** `/etc/nginx/sites-available/aerocar`
  -- **Caminho Novos Clientes Produção:** `/var/www/<ClientName>/AeroCar`
  -- **Caminho Novos Clientes Homologação:** `/var/www/<ClientName>/hml/AeroCar`
  -- **Caminho Novos Clientes Desenvolvimento:** `/var/www/<ClientName>/dev/AeroCar`
- **Usuário SSH:** `root`
- **Comando de Acesso:** `ssh root@76.13.71.38`
- **Banco de Dados Oficial:** PostgreSQL (Via Docker Volume `aerocar_db_data`)

### Tabela de Ambientes

| Ambiente | Função | URL | Caminho na VPS |
| :--- | :--- | :--- | :--- |
| **DEV** | Desenvolvimento local | `localhost:5000` | N/A |
| **HML** | Homologação / Testes | `aerocar.kran.technology/Dexco/hml/` | `/var/www/Dexco/hml/AeroCar` |
| **PRD** | Produção | `kran.technology/Dexco/AeroCar` | `/var/www/Dexco/AeroCar` |
| **DEMO** | Demonstração Comercial | `aerocar.kran.technology/demo` | `/var/www/aerocar-demo` |

- **Gerenciador de Arquivos:** `https://aerocar.kran.technology/filebrowser/`
- **Serviço File Browser:** `filebrowser.service`
- **Porta Interna FileBrowser:** `8080` (Proxy reverso via Nginx)

---

## Deploy Branch Strategy

Os ambientes são alimentados pelos seguintes padrões de branch (definidos no `AERO-STANDARDS.md`):

- **Produção (PRD)**: `client/<nome>/v<versão>` (ex: `client/dexco/v1.0.0`)
- **Homologação (HML)**: Geralmente releases candidates ou `client/<nome>/hml`
- **Demo**: `main`

---

## Procedimento de Upgrade Seguro (Checklist Produção)

> [!IMPORTANT]
> **Antes de começar:** Certifique-se de que todas as alterações feitas em branches de desenvolvimento (`dev/p/...`) foram devidamente **unificadas (merge)** no branch `main` e enviadas ao GitHub (`git push`). O servidor sempre puxa do Git para buildar os contêineres.

Para atualizar o servidor sem erros, siga rigorosamente esta sequência adaptada para o ecossistema Docker + PostgreSQL:

### 1. Acesso e Preparação
> [!CAUTION]
> **Contexto de Pasta**: Verifique sempre se você está na pasta correta do ambiente que deseja atualizar (`aerocar-demo` vs `Dexco/AeroCar`).

```bash
# Entrar na pasta do projeto do cliente
cd /var/www/Dexco/AeroCar
```

### 2. Backup de Segurança do PostgreSQL (CRÍTICO)
Como o banco agora é PostgreSQL em contêiner, o backup é feito via `pg_dump` antes de derrubar os serviços.

```bash
mkdir -p backups

# Gerar o dump do banco de dados de produção
# Substitua 'aerocar-db' pelo nome exato do contêiner do banco no docker-compose
docker exec -t aerocar-db pg_dump -U postgres -d aerocar_db -F c > backups/aerocar_backup_$(date +%Y%m%d_%H%M).dump
```

### 3. Atualização de Código
```bash
# Limpar referências antigas e baixar novas do GitHub
git fetch --prune origin

# Entrar no branch de produção correspondente
git checkout client/dexco/v1.0.0

# Puxar as últimas alterações
git pull origin client/dexco/v1.0.0
```

### 4. Configuração de Variáveis de Ambiente (.env)
> [!WARNING]
> O arquivo `.env` não é versionado no Git. Verifique se ele existe no servidor e possui as variáveis obrigatórias para a aplicação e para o rodapé visual (Padrão Aero).

Verifique o arquivo `.env` na raiz do servidor:
```ini
DATABASE_URL=postgresql://user:pass@db_host:5432/aerocar_db
APP_ENV=PRD
APP_SUFFIX=
```

### 5. Build e Reinicialização dos Contêineres
```bash
# Reconstrói a imagem da aplicação (instalando novos requirements.txt, se houver)
docker-compose build

# Reinicia os contêineres em background removendo os órfãos
docker-compose up -d --remove-orphans
```

### 6. Aplicação de Migrações (Banco de Dados)
> [!WARNING]
> A migração agora é feita diretamente dentro do contêiner da aplicação web utilizando o Flask-Migrate (Alembic).

```bash
# Executa o upgrade do banco de dados no contêiner da aplicação
docker exec -it aerocar-app flask db upgrade
```

### 7. Verificação de Logs
```bash
# Verifica se os serviços subiram sem erros (procure por conexões recusadas no BD)
docker-compose logs --tail=50 -f
```

---

## Gerenciador de Arquivos (File Browser)

O File Browser está configurado como um Proxy Reverso através do Nginx, permitindo a gestão visual de arquivos (como os buckets de fotos de avarias e habilitações) diretamente pelo navegador.

### 1. Configurações de Acesso
- **URL:** `https://filebrowser.kran.technology/filebrowser/login`
- **Utilizador:** `padula.one`
- **Escopo (Scope):** `/` (Acesso total à raiz do servidor)
- **Base de Dados:** `/etc/filebrowser/filebrowser.db`

> [!WARNING]
> **Segurança de Senha**: O sistema exige um mínimo de 12 caracteres. Alterações de senha via interface ou CLI devem respeitar este limite.

### 2. Integração Nginx
A rota está definida no arquivo `/etc/nginx/sites-available/aerocar-landing`. 
- **Upload Limit:** Configurado para `500M` no bloco `client_max_body_size` para suportar o upload de fotos de alta resolução no check-in/check-out dos veículos.

---

## Comandos Úteis (CLI Dockerizada)

Todos os comandos de gestão da aplicação devem ser executados **dentro do contêiner** da aplicação (assumindo que o nome do contêiner seja `aerocar-app`):

- `docker exec -it aerocar-app flask bootstrap`: Faz o setup completo inicial (DB + Admin Global + Unidades).
- `docker exec -it aerocar-app flask db upgrade`: Aplica as migrações pendentes no PostgreSQL.
- `docker exec -it aerocar-app flask create-admin`: Cria um novo usuário administrador via terminal.
- `docker exec -it aerocar-app flask test-email`: Testa as configurações de SMTP e notificações de frota.

### Gerenciamento do File Browser
- `systemctl restart filebrowser`: Reinicia o serviço do gerenciador de arquivos.
- `systemctl stop filebrowser`: Para o serviço (necessário para manipulação direta do banco `.db` do próprio FileBrowser).
- `filebrowser users update padula.one --password <nova_senha> --database /etc/filebrowser/filebrowser.db`: Atualiza senha via terminal.

---

## Scripts de Manutenção (./00_temp/)

Para scripts utilitários de uso único ou migrações manuais localizadas na pasta `00_temp/`, deve-se seguir o padrão de injeção de diretório raiz para garantir a integridade do contexto Flask:

```python
import sys, os
# Sincroniza o contexto com a raiz do projeto
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(root)
sys.path.append(root)

from app import create_app
app = create_app()
# ... lógica do script
```

Este padrão garante que o script carregue o `.env` correto, encontre os modelos SQLAlchemy e as rotas sem erros de importação.

# COMANDOS RÁPIDOS

## Ativar o ambiente virtual
source .venv/Scripts/activate
## Garantir que as dependências do Padrão Aero estão instaladas
pip install -r requirements.txtpip install -r requirements.txt
## Rodar a aplicação
python app.py

## Manter dados

### Parar o serviço
docker compose stop
### 1. Remover o serviço mantendo os dados
docker compose down
## Reiniciar completamente Apaga dados
### 1. Apaga totalmente o banco de dados quebrado e seu volume raiz
docker compose down -v

## 2. Sobe um banco de dados 100% virgem
docker compose up db -d
## 3. Exclui a pasta de migrações que falhou no passo anterior (para não misturar)
rm -rf migrations
## 4. Inicia as migrações no seu projeto
flask db init
## 5. Mapeia todo o seu código LGPD para gerar a versão #1 limpa
flask db migrate -m "Schema AeroCar Completo LGPD"
## 6. Injeta essas tabelas no banco de dados novo que subimos no passo 2
flask db upgrade
## 7. Preenche com o Admin e Unidades iniciais
flask bootstrap

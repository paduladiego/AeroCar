---
trigger: always_on
---

# AeroCar Global Development Constraints

Este documento define as regras de sistema inegociáveis para o desenvolvimento do ecossistema AeroCar. O Agente deve validar cada implementação contra estas restrições.

## 1. Padrões de Codificação Python (PEP 8 & PEP 257)
O código deve ser escrito para legibilidade e manutenção a longo prazo.
- **Indentação:** Use estritamente 4 espaços por nível de indentação.
- **Comprimento de Linha:** Limite linhas de código a 79 caracteres e docstrings/comentários a 72 caracteres.
- **Naming Conventions:** 
    - Funções e Variáveis: `snake_case`.
    - Classes: `CapWords`.
    - Constantes: `UPPER_CASE_WITH_UNDERSCORES`.
- **Importações:** Agrupe em ordem: (1) Standard Library, (2) Third-party, (3) Local. Use uma linha em branco entre os grupos.
- **Documentação:** Docstrings são obrigatórias para todos os módulos, funções e classes públicas seguindo a PEP 257.

## 2. Segurança e Conformidade (LGPD & Privacy by Design)
Dado que o sistema lida com dados sensíveis de motoristas e frotas, as seguintes medidas são obrigatórias:
- **Autenticação:** Senhas devem usar hash **Argon2** com adição de **Pepper** (armazenado em variável de ambiente).
- **Criptografia em Repouso:** Documentos sensíveis (CNH, Avarias) e dados de incidentes devem ser protegidos e criptografados individualmente usando a biblioteca `cryptography` (Fernet) antes da persistência no banco de dados.
- **Gestão de Segredos:** Chaves de criptografia, segredos de API e o Pepper nunca devem estar no código (*hardcoded*). Utilize exclusivamente arquivos `.env`.
- **Minimização de Dados:** Siga o princípio de coletar apenas o estritamente necessário para a gestão da frota.

## 3. Arquitetura do Sistema (AeroCar)
- **Agilidade no Dev:** Utilize preferencialmente o **Ambiente Virtual (venv)** para todo o processamento e desenvolvimento ativo, visando rapidez e menor atrito.
- **Docker para Releases:** Reserve o uso de **Docker & Docker Compose** exclusivamente para versões finais, estáveis e para o fechamento da aplicação para publicação.
- **Centralização de Dados:** Toda operação de reserva ou alteração de status de veículo deve gerar um log estruturado contendo timestamp, ID do autor e status.
- **Princípio DRY:** Verifique a base de código existente antes de criar novas utilidades para evitar redundância.

## 4. Diferenciação de Contexto
- **./ (Raiz):** Reservada para o sistema **AeroCar** (Gestão de Frota). Tecnologia: Python 3.12+, Flask, PostgreSQL.

## 5. Fluxo de Trabalho do Agente
- **Artifact-First:** Para tarefas complexas, o Agente deve primeiro gerar um `Implementation Plan` antes de modificar arquivos.
- **Conformidade de Skill:** Sempre que o sistema for o foco, a skill `@aerocar-architect` deve ser consultada para diretrizes de logística e manutenção.

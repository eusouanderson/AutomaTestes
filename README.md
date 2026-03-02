# AutomaTestes

Plataforma profissional para gerar e executar testes Robot Framework a partir de prompts em linguagem natural, com LLM via Ollama e arquitetura preparada para crescimento.

## Stack

- Backend: FastAPI
- Frontend: Jinja2 + HTMX (server-driven)
- LLM: Ollama em container dedicado
- Testes: Pytest
- Gerenciamento: Poetry
- Execução: Docker + docker-compose

## Arquitetura

O projeto aplica Clean Architecture com separação clara entre domínio, serviços, infraestrutura e API:

- `app/domain`: contratos e modelos de negócio
- `app/services`: casos de uso (geração e execução)
- `app/infrastructure`: persistência em filesystem
- `app/api`: rotas e injeção de dependência
- `app/core`: configuração e logging

O contrato `LLMService` permite trocar Ollama por outro provider (OpenAI, Azure, etc.) sem quebrar regras do domínio.

## Estrutura

```text
automa-testes/
├── pyproject.toml
├── README.md
├── .env
├── docker-compose.yml
├── Dockerfile
├── .dockerignore
├── app/
│   ├── main.py
│   ├── core/
│   ├── api/
│   ├── domain/
│   ├── services/
│   ├── infrastructure/
│   ├── templates/
│   └── static/
├── generated_tests/
└── tests/
    ├── unit/
    └── integration/
```

## Subir com Docker

```bash
docker compose up -d --build
```

Aplicação disponível em:

- Web/API: `http://localhost:8000`
- Ollama: `http://localhost:11434`

## Baixar modelo no Ollama

Após subir os containers:

```bash
docker compose exec ollama ollama pull qwen2.5-coder:7b
```

Se ocorrer erro TLS/certificado (`x509: certificate signed by unknown authority`), configure no `.env`:

- `HTTPS_PROXY` / `HTTP_PROXY` (se sua rede usa proxy)
- `NO_PROXY` incluindo `ollama` e `automa-testes`
- `SSL_CERT_FILE` (bundle de certificados confiáveis)

E coloque o certificado corporativo `.crt` em `certs/` (ex.: `certs/corporate-root.crt`).
O container Ollama importa automaticamente os certificados dessa pasta na inicialização.

Depois reinicie:

```bash
docker compose up -d --build
```

## Uso

1. Acesse `http://localhost:8000`
2. Escreva o prompt no formulário
3. Clique em **Gerar Teste**
4. Execute o `.robot` gerado no bloco de execução

Os testes ficam persistidos no volume Docker `generated_tests`.

## API principal

- `POST /api/tests/generate`
- `GET /api/tests`
- `GET /api/tests/{file_name}`
- `POST /api/execution/run`
- `GET /api/llm/health`
- `GET /api/llm/models`

## Poetry Scripts

- `poetry run start`
- `poetry run dev`
- `poetry run test`
- `poetry run lint`

## Testes locais

```bash
poetry install
poetry run pytest
```

## Decisões arquiteturais

- FastAPI para performance ASGI e boa modelagem de APIs
- Jinja2 + HTMX para frontend leve e baixa complexidade
- Serviços orientados a contratos para facilitar substituição de LLM
- Persistência em filesystem para MVP com evolução simples para banco/obj storage

## Próximos passos sugeridos

- Cache de prompts/respostas por hash
- Histórico de execuções com banco relacional
- Versionamento semântico de testes por projeto
- Multi-projetos com isolamento de workspaces
# AutomaTestes

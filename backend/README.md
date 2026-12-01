# Backend — Monitoramento Hidrológico

API REST em **Python + Django** para consultar estações hidrológicas fictícias e observações sintéticas de nível de rios e chuva, persistidas em SQLite.

> **Dados simulados, sem finalidade operacional.** Esta API não recebe medições de rios reais.

[Navegar para o README principal](../README.md) · [Ver integração com o frontend](../frontend/README.md#integração-com-a-api)

## Responsabilidades

- Disponibilizar listagem, detalhes, resumos e séries históricas de estações.
- Validar métricas (`level` e `rain`) e períodos de consulta de 1 a 72 horas.
- Persistir estações e observações com integridade relacional e ordenação cronológica.
- Gerar dados sintéticos em CSV e importá-los no SQLite.
- Expor documentação OpenAPI com Swagger UI e ReDoc.
- Proteger operações de escrita em estações por autenticação.

## Tecnologias e dependências

- **Python e Django 6.1.2:** aplicação, migrações e ORM.
- **Django REST Framework 3.18.3:** views, serialização e autenticação.
- **SQLite:** persistência relacional local.
- **django-filter:** filtragem de estações.
- **django-cors-headers:** autorização de origens do frontend.
- **django-environ:** configuração por variáveis de ambiente.
- **drf-spectacular:** esquema OpenAPI, Swagger UI e ReDoc.

A lista completa de versões está em [`requirements.txt`](requirements.txt).

## Estrutura de diretórios

```text
backend/
├── README.md
├── manage.py
├── requirements.txt
├── .env.example
├── setup/
│   ├── settings.py              # Configuração do Django e CORS
│   └── urls.py                  # Rotas globais, documentação e token
└── api/
    ├── models.py                # Station e Observation
    ├── views.py                 # StationViewSet, summary e series
    ├── serializers.py           # Serialização de respostas
    ├── filters.py               # Filtros de estações
    ├── urls.py                  # Roteador DRF
    ├── schemas.py               # Esquemas de ações da API
    ├── renderers.py             # Renderização da série
    ├── scripts/seed.py          # Geração dos arquivos CSV
    ├── data/                    # CSVs gerados
    ├── management/commands/     # Comando import_csv
    ├── migrations/              # Migrações do banco
    └── tests/                   # Suítes de testes automatizados
```

As entidades são **Station** (identificador textual, nome, rio e município) e **Observation** (estação, métrica, horário, valor, unidade e origem). Uma estação possui várias observações. As métricas são nível em metros (`m`) e chuva em milímetros por hora (`mm/h`); as observações usam UTC e origem sintética.

## Endpoints e funcionalidades da API

URL base local: `http://127.0.0.1:8000/api`.

- `GET /api/stations` — lista estações; permite filtros definidos em `api/filters.py`.
- `GET /api/stations/{id}` — consulta uma estação específica.
- `GET /api/stations/{id}/summary` — retorna identificação da estação e últimas leituras de nível e chuva (`latest_readings`), com indicador `is_simulated`.
- `GET /api/stations/{id}/series?metric=level&hours=24` — série de nível em `m`.
- `GET /api/stations/{id}/series?metric=rain&hours=24` — série de chuva em `mm/h`.
- `POST /api/stations` — cria uma estação; exige autenticação.
- `PUT`, `PATCH` ou `DELETE /api/stations/{id}` — modifica ou exclui uma estação; exige autenticação.
- `POST /api/token/` — obtém token com usuário e senha cadastrados.

**Regras da série:** `metric` é obrigatório (`level` ou `rain`); `hours` é opcional, inteiro entre 1 e 72 (padrão 24). O período é calculado a partir do horário atual do servidor. A resposta inclui `station_id`, `metric`, `unit`, `hours`, `simulated`, `source` e `points`, em ordem cronológica. A API não cria pontos para horários sem observações.

As rotas de estações **não têm barra final**. Filtros inválidos retornam HTTP 400 e estações inexistentes retornam HTTP 404. Para o formato detalhado das respostas, consulte [Swagger UI](http://127.0.0.1:8000/api/docs/) com o servidor iniciado.

O frontend utiliza as consultas públicas descritas em [Integração com a API](../frontend/README.md#integração-com-a-api).

## Autenticação e permissões

As consultas GET são públicas. A configuração do DRF utiliza `IsAuthenticatedOrReadOnly`, `TokenAuthentication` e `SessionAuthentication` para exigir autenticação nas operações de escrita.

Para criar um usuário local, dentro de `backend/` e com o ambiente ativo:

```bash
python manage.py createsuperuser
```

Com a API iniciada, solicite um token:

```bash
curl -X POST http://127.0.0.1:8000/api/token/ -d "username=SEU_USUARIO" -d "password=SUA_SENHA"
```

Nas operações autenticadas, envie o cabeçalho `Authorization: Token SEU_TOKEN`. Não exponha tokens no código do frontend.

## Configuração e variáveis de ambiente

Copie [`.env.example`](.env.example) para `.env` dentro de `backend/` e configure:

```dotenv
DJANGO_SECRET_KEY=SUBSTITUA_POR_UMA_CHAVE_GERADA
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

Gere uma chave de desenvolvimento com:

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

Não versione `.env`. A configuração CORS permite, por padrão, `http://localhost:5173` e `http://127.0.0.1:5173`. Se a origem do Vite mudar, revise `CORS_ALLOWED_ORIGINS` em `setup/settings.py`. A variável usada pelo cliente React está descrita no [README do frontend](../frontend/README.md#configuração-e-variáveis-de-ambiente).

## Instalação e execução

**Pré-requisitos:** Python compatível com as dependências fixadas, Git e terminal. Execute a partir da raiz do repositório:

```bash
cd backend
python -m venv .venv
```

Ative o ambiente virtual:

```powershell
# Windows / PowerShell
.\.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source .venv/bin/activate
```

Instale os pacotes:

```bash
python -m pip install -r requirements.txt
```

Configure o `.env` conforme [Configuração e variáveis de ambiente](#configuração-e-variáveis-de-ambiente). Em seguida:

```bash
python manage.py migrate
python api/scripts/seed.py
python manage.py import_csv
python manage.py runserver
```

O seed gera `api/data/stations.csv` e `api/data/observations.csv`. O comando de importação carrega os registros no banco usando o Django ORM. A importação evita duplicar a mesma chave lógica; como o seed usa o horário UTC atual, execuções em horas diferentes podem adicionar novas observações.

Após iniciar o backend, execute o [frontend](../frontend/README.md#instalação-e-execução) em outro terminal.

## Execução dos testes

Dentro de `backend/`, com o ambiente virtual ativo e `.env` configurado:

```bash
python manage.py test
```

Para executar as suítes separadamente:

```bash
python manage.py test api.tests.test_unit
python manage.py test api.tests.test_api
```

Os testes existentes cobrem cenários de resumo e série, incluindo métricas inválidas, limites de período, ordenação e estação inexistente.

## Documentação da API: Swagger e ReDoc

Com `python manage.py runserver` em execução:

- [Swagger UI — explorar e testar endpoints](http://127.0.0.1:8000/api/docs/)
- [ReDoc — consultar a referência da API](http://127.0.0.1:8000/api/redoc/)
- [Esquema OpenAPI](http://127.0.0.1:8000/api/schema/)

## Navegação

- [README principal — visão geral e equipe](../README.md)
- [README do frontend — interface e integração](../frontend/README.md)

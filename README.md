# Monitoramento Hidrológico Fullstack

Aplicação acadêmica para consulta e visualização de **dados sintéticos** de nível de rios e precipitação em três estações fictícias. O sistema integra uma API REST em **Python + Django** a uma interface web em **React + TypeScript**.

> **Dados simulados, sem finalidade operacional.** As observações não representam rios reais e não devem fundamentar alertas ou decisões.

## Sobre o projeto

A aplicação permite selecionar estações, consultar a leitura mais recente de nível (`m`) e chuva (`mm/h`) e visualizar séries históricas com períodos de 12, 24 ou 48 horas no painel. As observações utilizam horários UTC; períodos sem leituras não são preenchidos artificialmente.

A página inicial apresenta o projeto, a equipe e os acessos à API; o painel apresenta os dados. O sistema não integra sensores reais nem oferece previsões ou alertas hidrológicos.

## Tecnologias

- **Backend:** Python 3.14.6, Django 6.1.2, Django REST Framework 3.18.3, SQLite, django-filter e django-cors-headers.
- **Documentação da API:** drf-spectacular, Swagger UI e ReDoc.
- **Frontend:** React 19, TypeScript 6, React Router 7, Vite 8, Recharts 3 e CSS.
- **Dados de demonstração:** geração de CSV por script Python e importação pelo Django ORM.

As versões completas constam de [`backend/requirements.txt`](backend/requirements.txt) e [`frontend/package.json`](frontend/package.json).

## Arquitetura

```text
Navegador (React + TypeScript)
          |
          | HTTP / JSON
          v
API REST (Django + DRF)
          |
          | Django ORM
          v
      SQLite

Script Python de seed -> CSVs -> comando import_csv -> SQLite
```

O frontend consome endpoints públicos de estações, resumo e séries. Operações de escrita em estações exigem autenticação. Consulte [as rotas e permissões no README do backend](backend/README.md#endpoints-e-funcionalidades-da-api) e [o consumo da API no README do frontend](frontend/README.md#integração-com-a-api).

## Estrutura do repositório

```text
monitoramento-hidrologico-fullstack/
├── README.md
├── backend/
│   ├── README.md
│   ├── manage.py
│   ├── requirements.txt
│   ├── .env.example
│   ├── setup/                  # Configuração e URLs do Django
│   └── api/                    # Models, serializers, views, filters, tests, schemas, renderers e dados
└── frontend/
    ├── README.md
    ├── package.json
    ├── .env.example
    ├── public/                 # Recursos estáticos
    └── src/                    # Páginas, componentes, serviços e tipos
```

## Execução local

**Pré-requisitos:** Git, Python 3.14.6 compatível com `backend/requirements.txt`, Node.js e npm compatíveis com `frontend/package.json`.

```bash
git clone https://github.com/vitorhngo/monitoramento-hidrologico-fullstack.git
cd monitoramento-hidrologico-fullstack
```

1. Configure e inicie a API seguindo [instalação e execução do backend](backend/README.md#instalação-e-execução). Isso inclui ambiente virtual, `.env`, migrações, geração dos CSVs e importação dos dados.
2. Em outro terminal, instale e inicie a interface seguindo [instalação e execução do frontend](frontend/README.md#instalação-e-execução). Configure `VITE_API_BASE_URL` para apontar para o servidor Django.
3. Abra a URL exibida pelo Vite (habitualmente `http://localhost:5173/`). A página inicial fica em `/` e o painel em `/painel`.

Por padrão, a API local fica em `http://127.0.0.1:8000/api/`. Os dois servidores precisam permanecer ativos para consultar os dados simulados disponibilizados pela API.

## Equipe

- **Vitor Hugo da Silva Araújo:** [GitHub](https://github.com/vitorhngo) · [LinkedIn](https://www.linkedin.com/in/vitorsilvadev/)
- **Renato Moreira Santos Faria:** [GitHub](https://github.com/renasrenas2) · [LinkedIn](https://www.linkedin.com/in/renato-moreira-31a53b379/)
- **Gustavo Michel Luna Ribeiro:** [GitHub](https://github.com/gustavomchel) · [LinkedIn](https://www.linkedin.com/in/gustavo-ribeiro-549463425/)

## Documentação

- [README do backend — API, autenticação, testes e configuração](backend/README.md)
- [README do frontend — páginas, componentes e integração](frontend/README.md)

# Frontend — Monitoramento Hidrológico

Interface web em **React + TypeScript** para apresentar o projeto e explorar estações hidrológicas fictícias, últimas leituras e séries históricas de nível e precipitação. A aplicação consome a API REST Django do mesmo repositório.

> **Dados simulados, sem finalidade operacional.** A interface é uma demonstração acadêmica; não representa monitoramento de rios reais.

[README principal](../README.md) · [Configuração do backend](../backend/README.md#instalação-e-execução)

## Descrição e responsabilidades

- Apresentar uma página inicial com informações do projeto, equipe e links para a API.
- Oferecer um painel para selecionar estação e identificar rio e município.
- Mostrar últimas leituras de nível (`m`) e precipitação (`mm/h`), com horário.
- Alternar séries históricas de nível e chuva e períodos de 12, 24 ou 48 horas.
- Tratar carregamento, falha de requisição e ausência de observações.
- Permitir navegação responsiva e uso de controles acessíveis por teclado.

## Tecnologias e dependências

- **React 19 e React DOM:** componentes e estado.
- **TypeScript 6:** tipagem de dados e componentes.
- **React Router DOM 7:** navegação entre a página inicial e o painel.
- **Vite 8:** desenvolvimento e compilação.
- **Recharts 3:** gráficos de observações.
- **CSS:** estilos e responsividade.
- **ESLint:** análise estática.

Consulte [`package.json`](package.json) e `package-lock.json` para as versões declaradas e resolvidas.

## Estrutura de diretórios

```text
frontend/
├── README.md
├── .env.example
├── package.json
├── package-lock.json
├── vite.config.ts
├── public/                    # Imagens e recursos estáticos
└── src/
    ├── App.tsx                # Rotas da aplicação
    ├── main.tsx               # Inicialização do React
    ├── pages/
    │   ├── Dashboard.tsx      # Painel e estado das consultas
    │   └── home/              # Página inicial, conteúdo e estilos
    ├── components/
    │   ├── MeasurementCard.tsx
    │   └── HistoryChart.tsx
    ├── services/
    │   ├── api.ts
    │   ├── stationService.ts
    │   ├── summaryService.ts
    │   └── seriesService.ts
    ├── types/                 # Tipos de estações e leituras
    ├── App.css
    └── index.css
```

## Páginas e componentes principais

- **`/` — `Home`:** apresentação do projeto, funcionalidades, equipe, instituições e acessos à API, Swagger UI e ReDoc. O conteúdo da equipe e os links ficam em `pages/home/content.ts`.
- **`/painel` — `Dashboard`:** seleção de estação, identificação de rio e município, cartões de resumo, escolha de métrica e período, gráfico e mensagens de estado.
- **`App.tsx`:** define as rotas `/` e `/painel`; endereços desconhecidos redirecionam para `/`.
- **`MeasurementCard`:** apresenta uma leitura recente com valor, unidade e horário.
- **`HistoryChart`:** visualiza os pontos históricos conforme a métrica selecionada.

No painel, o histórico exibe carregamento, erro com botão **Tentar novamente** e mensagem para série vazia. A listagem e o resumo apresentam mensagens próprias em caso de falha. Os controles permitem alternar `level`/`rain` e 12/24/48 horas.

## Integração com a API

O fluxo de consulta é:

```text
SQLite -> Django REST API -> services/api.ts (fetch)
                                   |
                                   +-> stationService -> Dashboard (estações)
                                   +-> summaryService -> MeasurementCard
                                   +-> seriesService  -> HistoryChart
```

O frontend consome os seguintes endpoints **públicos**:

- `GET /api/stations` — popula o seletor de estações.
- `GET /api/stations/{id}/summary` — obtém as leituras recentes para os cartões.
- `GET /api/stations/{id}/series?metric=level&hours=24` — consulta o histórico de nível.
- `GET /api/stations/{id}/series?metric=rain&hours=24` — consulta o histórico de chuva.

O cliente HTTP em `services/api.ts` usa `fetch`, verifica a resposta e interpreta JSON. O painel utiliza identificadores textuais como `EST-01`; o resumo fornece `latest_readings` e a série fornece `points`. A seleção de estação, métrica ou período dispara novas consultas; respostas antigas são ignoradas após a mudança de seleção.

Não é necessário token para essas consultas. Para parâmetros, respostas, autenticação de escrita e documentação interativa, consulte [Endpoints e funcionalidades da API](../backend/README.md#endpoints-e-funcionalidades-da-api).

## Configuração e variáveis de ambiente

Copie [`.env.example`](.env.example) para `.env` dentro de `frontend/`:

```dotenv
VITE_API_BASE_URL=http://127.0.0.1:8000
```

A variável aponta para a origem do servidor Django; os serviços acrescentam as rotas `/api/...`. O backend precisa estar iniciado e permitir a origem do frontend via CORS. Por padrão, a configuração Django contempla `http://localhost:5173` e `http://127.0.0.1:5173`. Para outras portas ou origens, consulte [Configuração e variáveis de ambiente do backend](../backend/README.md#configuração-e-variáveis-de-ambiente).

Não inclua segredos ou tokens privados em variáveis `VITE_`, pois são expostas no código entregue ao navegador.

## Instalação e execução

**Pré-requisitos:** Node.js e npm compatíveis com as dependências, Git e navegador atualizado. Na raiz do repositório:

```bash
cd frontend
npm ci
```

Crie o `.env` conforme [Configuração e variáveis de ambiente](#configuração-e-variáveis-de-ambiente). Inicie o [backend](../backend/README.md#instalação-e-execução) em outro terminal e depois execute:

```bash
npm run dev
```

Abra a URL informada pelo Vite (habitualmente `http://localhost:5173/`). Use `/` para a página inicial e `/painel` para visualizar as estações. Mantenha o servidor Django ativo para carregar as consultas.

Outros comandos disponíveis:

- `npm run build` — verifica TypeScript e produz o build.
- `npm run preview` — pré-visualiza o build localmente.
- `npm run lint` — executa ESLint.

No PowerShell, caso o script `npm.ps1` seja bloqueado, use `npm.cmd ci` e `npm.cmd run dev`.

## Navegação

- [README principal — projeto, tecnologias, arquitetura e equipe](../README.md)
- [README do backend — API, configuração, autenticação e testes](../backend/README.md)

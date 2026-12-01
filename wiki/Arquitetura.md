# Architecture

## Arquitetura do sistema

O projeto utiliza uma arquitetura cliente-servidor, com frontend e backend desacoplados.

O frontend é responsável pela interface e pela interação com o usuário. O backend disponibiliza os dados e as funcionalidades por meio de uma API REST.

## Componentes

### Frontend

Desenvolvido com React, TypeScript e Vite.

Responsabilidades:

- Apresentar a interface do sistema.
- Permitir a seleção de estações e métricas.
- Solicitar dados à API.
- Exibir indicadores e gráficos.
- Tratar estados de carregamento e erros.

### Backend

Desenvolvido com Python, Django e Django REST Framework.

Responsabilidades:

- Disponibilizar os endpoints da API.
- Aplicar as regras de negócio.
- Consultar e filtrar os registros.
- Processar os dados solicitados.
- Serializar as respostas em JSON.

### Banco de dados

Responsável pelo armazenamento das informações das estações e observações hidrológicas.

- SQLite: ambiente de desenvolvimento local.
- PostgreSQL: ambiente de produção.

## Modelagem de dados

O sistema utiliza duas entidades principais.

### Station

Representa uma estação de monitoramento.

Atributos principais:

- `id`: identificador da estação.
- `name`: nome da estação.
- `river`: rio monitorado.
- `municipality`: município da estação.

### Observation

Representa uma medição registrada por uma estação.

Atributos principais:

- `id`: identificador da observação.
- `station`: relacionamento com a estação.
- `metric`: tipo de medição.
- `value`: valor registrado.
- `unit`: unidade de medida.
- `timestamp`: data e horário da medição.

### Relacionamento

- Uma estação pode possuir várias observações.
- Cada observação pertence a uma única estação.
- O relacionamento entre Station e Observation é de um para muitos.

```mermaid
erDiagram
    STATION ||--o{ OBSERVATION : possui

    STATION {
        string id PK
        string name
        string river
        string municipality
    }

    OBSERVATION {
        int id PK
        string station FK
        string metric
        decimal value
        string unit
        datetime timestamp
    }
```

## Fluxo de comunicação

1. O usuário acessa o painel pelo frontend.
2. O frontend realiza uma requisição HTTP à API.
3. O backend recebe a solicitação e identifica o endpoint.
4. As regras de negócio são aplicadas.
5. O ORM realiza as consultas ao banco de dados.
6. O backend processa e serializa os resultados.
7. A API retorna uma resposta JSON.
8. O frontend interpreta os dados e atualiza a interface.

## Endpoints principais

- `GET /api/stations/`: lista as estações disponíveis.
- `GET /api/stations/{id}/summary/`: retorna o resumo de uma estação.
- `GET /api/stations/{id}/series/?metric=level&hours=24`: retorna o histórico do nível do rio.
- `GET /api/stations/{id}/series/?metric=rain&hours=24`: retorna o histórico de precipitação.

## Documentação da API

A API possui documentação interativa gerada com drf-spectacular.

- **Swagger:** `/api/docs/`
- **ReDoc:** `/api/redoc/`
- **Schema OpenAPI:** `/api/schema/`
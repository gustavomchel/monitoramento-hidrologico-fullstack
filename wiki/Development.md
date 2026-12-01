# Development

## Ciclo de desenvolvimento

O desenvolvimento do projeto segue um fluxo organizado em etapas:

```mermaid
flowchart TD
    A[Extração de requisitos] --> B[Regras de negócio]
    B --> C[Modelagem de dados]
    C --> D[Design e arquitetura]
    D --> E[Implementação]
    E --> F[Evolução]
    F --> G[Testes]
    G --> H[Implantação]
```

## Regras de negócio

### Estações

- Cada estação possui um identificador único.
- As estações possuem nome, rio e município.
- A identificação da estação é utilizada nas consultas da API.

### Observações

- Cada observação pertence a uma estação.
- As medições são classificadas por métrica.
- As métricas disponíveis são `level` e `rain`.
- O nível do rio utiliza metros como unidade de medida.
- A precipitação utiliza milímetros por hora.
- Os registros possuem data e horário associados.
- Os dados são simulados e possuem finalidade demonstrativa.

### Consultas

- O histórico deve ser filtrado pela estação selecionada.
- A consulta deve considerar a métrica informada.
- O período de consulta deve respeitar o intervalo permitido de 1 a 72 horas.
- O resumo deve apresentar informações calculadas a partir dos registros disponíveis.
- As datas devem ser retornadas em formato ISO 8601, utilizando UTC.
- A API deve retornar respostas apropriadas para identificadores ou parâmetros inválidos.

## Organização do Git

O projeto utiliza Git e GitHub para versionamento e colaboração.

### Branches

- `main`: versão consolidada e entregas das Sprints.
- `develop`: branch de integração das funcionalidades.
- `feat/*`: implementação de novas funcionalidades.
- `fix/*`: correção de erros e ajustes.

### Fluxo de trabalho

```mermaid
flowchart TD
    A[main] --> B[develop]
    B --> C[feature]
    C --> D[Implementação]
    D --> E[Testes locais]
    E --> F[Pull Request]
    F --> G[Revisão]
    G --> H[develop]
```

### Pull Requests

As Pull Requests são utilizadas para integrar alterações à branch `develop`.

Contém:

- Descrição objetiva das alterações.
- Lista das implementações realizadas.
- Testes executados.

## Boas práticas

- Manter a separação de responsabilidades entre frontend e backend.
- Utilizar o ORM do Django para consultas ao banco de dados.
- Evitar duplicação de regras de negócio.
- Manter os nomes de classes, funções e variáveis claros.
- Criar branches específicas para cada alteração.
- Validar as implementações antes de abrir Pull Requests.
- Atualizar a documentação quando houver mudanças relevantes.
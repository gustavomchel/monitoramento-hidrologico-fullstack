# Home

## Visão geral

O **Monitoramento Hidrológico** é uma aplicação web fullstack desenvolvida para consultar e visualizar dados simulados de monitoramento de estações hidrológicas.

O sistema permite acompanhar informações de nível dos rios e intensidade de precipitação, com consultas por estação e período.

## Objetivos

- Desenvolver uma aplicação web com frontend e backend desacoplados.
- Disponibilizar dados hidrológicos por meio de uma API REST.
- Apresentar informações de forma visual e organizada.
- Aplicar conceitos de modelagem de dados, arquitetura cliente-servidor, versionamento e testes.

## Escopo

O projeto contempla:

- Cadastro e consulta de estações hidrológicas.
- Consulta de informações resumidas por estação.
- Histórico de medições de nível e precipitação.
- Seleção de métricas e períodos de consulta.
- Visualização dos dados por meio de gráficos e indicadores.
- Documentação e implantação da aplicação.

**Limitação:** os dados utilizados são fictícios e simulados. O sistema tem finalidade demonstrativa e não deve ser utilizado para monitoramento ou tomada de decisões sobre rios reais.

## Tecnologias

- **Frontend:** React, TypeScript e Vite.
- **Backend:** Python, Django e Django REST Framework.
- **Banco de dados:** SQLite em ambiente local e PostgreSQL em produção.
- **Documentação da API:** drf-spectacular, Swagger e ReDoc.
- **Versionamento:** Git e GitHub.
- **Implantação:** Docker, Nginx e Render.

## Estrutura do Wiki

- **Home:** visão geral, objetivos e escopo do projeto.
- **Architecture:** arquitetura, modelagem de dados e comunicação entre os componentes.
- **Development:** regras de negócio, organização do Git e testes.
- **Deployment:** containers, Docker, Nginx, banco de dados e hospedagem no Render.
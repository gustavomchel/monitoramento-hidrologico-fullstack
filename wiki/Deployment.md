# Deploy no Render

## Monitoramento Hidrológico Fullstack

Guia de publicação do frontend React + TypeScript + Vite, backend Django REST Framework e banco PostgreSQL no Render.

## 1. Arquitetura de publicação

A aplicação utiliza uma arquitetura cliente-servidor, com frontend e backend publicados como serviços independentes.

| Serviço | Tecnologia | Hospedagem |
|---|---|---|
| Frontend | React + TypeScript + Vite | Render Static Site |
| Backend | Python + Django REST Framework | Render Web Service |
| Banco de dados | PostgreSQL | Render PostgreSQL |

### 1.1. Fluxo de comunicação

```mermaid
flowchart TD
    A[Usuário] --> B[Frontend React]
    B -->|Requisições HTTP / JSON| C[API REST]
    C --> D[Django REST Framework]
    D --> E[Models e ORM]
    E --> F[(PostgreSQL)]
    F --> E
    E --> D
    D --> C
    C --> B
```

### 1.2. Estrutura do repositório

A estrutura utilizada na publicação é:

```text
monitoramento-hidrologico-fullstack/
│
├── backend/
│   ├── api/
│   │   ├── data/
│   │   ├── management/
│   │   ├── migrations/
│   │   ├── scripts/
│   │   ├── models.py
│   │   ├── serializers.py
│   │   ├── urls.py
│   │   └── views.py
│   │
│   ├── setup/
│   │   ├── settings.py
│   │   ├── urls.py
│   │   └── wsgi.py
│   │
│   ├── manage.py
│   └── requirements.txt
│
├── frontend/
│   ├── public/
│   ├── src/
│   ├── package.json
│   ├── package-lock.json
│   ├── vite.config.ts
│   └── .env.example
│
└── README.md
```

A organização interna pode receber novos arquivos, mas os diretórios `backend/` e `frontend/` devem permanecer na raiz para corresponder às configurações de publicação descritas neste guia.

## 2. Preparação do ambiente local

### 2.1. Abrir o projeto e ativar o ambiente virtual

No terminal, entre na raiz do repositório:

```bash
cd ~/Documentos/versao/monitoramento-hidrologico-fullstack
```

Se o ambiente virtual estiver na raiz:

```bash
source venv/bin/activate
```

Se estiver dentro de `backend/`:

```bash
source backend/venv/bin/activate
```

Confirme o interpretador:

```bash
which python
python --version
```

Entre na pasta do backend:

```bash
cd backend
```

Os comandos Django deste guia devem ser executados a partir da pasta que contém `manage.py`.

### 2.2. Instalar as dependências

```bash
python -m pip install -r requirements.txt
```

Garanta que o `requirements.txt` contenha as dependências necessárias para produção:

```text
psycopg[binary]
gunicorn
whitenoise
django-cors-headers
```

- `psycopg`: conexão com PostgreSQL.
- `gunicorn`: servidor WSGI de produção.
- `whitenoise`: disponibilização dos arquivos estáticos.
- `django-cors-headers`: controle de acesso entre origens diferentes.

Não substitua as demais dependências do projeto por essa lista reduzida.

Depois de instalar os pacotes, atualize o arquivo de dependências, se necessário:

```bash
python -m pip freeze > requirements.txt
```

Revise o resultado antes de enviar ao GitHub. O `pip freeze` registra todas as dependências instaladas no ambiente virtual, inclusive pacotes que podem não ser necessários em produção.

## 3. Configuração do backend Django

### 3.1. Banco de dados: SQLite local e PostgreSQL em produção

No arquivo `backend/setup/settings.py`, configure o banco utilizando `DATABASE_URL` com fallback para SQLite:

```python
DATABASES = {
    "default": env.db(
        "DATABASE_URL",
        default=f"sqlite:///{BASE_DIR / 'db.sqlite3'}",
    )
}
```

Comportamento esperado:

| Ambiente | Banco utilizado |
|---|---|
| Desenvolvimento local | SQLite |
| Produção no Render | PostgreSQL |

Quando `DATABASE_URL` não estiver definida, o Django utiliza SQLite. Quando estiver definida, utiliza o banco indicado pela URL.

### 3.2. Variáveis de ambiente

O backend utiliza as seguintes variáveis:

| Variável | Desenvolvimento local | Render |
|---|---|---|
| `DJANGO_SECRET_KEY` | Chave local | Chave secreta de produção |
| `DJANGO_DEBUG` | `True` | `False` |
| `DJANGO_ALLOWED_HOSTS` | `localhost,127.0.0.1` | Hostname do backend |
| `DATABASE_URL` | Ausente para SQLite | Internal Database URL |

O arquivo `.env` deve permanecer local e não pode ser enviado ao GitHub.

O arquivo `.env.example` deve conter somente os nomes das variáveis e valores ilustrativos, sem credenciais reais.

Exemplo de `.env.example` do backend:

```env
DJANGO_SECRET_KEY=replace-with-your-own-secret-key
DJANGO_DEBUG=True
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1
```

A variável `DATABASE_URL` pode ser omitida no desenvolvimento local para utilizar SQLite.

### 3.3. WhiteNoise e arquivos estáticos

No `settings.py`, adicione o middleware do WhiteNoise logo após `SecurityMiddleware`:

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",

    # Demais middlewares existentes.
]
```

Configure os arquivos estáticos:

```python
STATIC_URL = "/static/"
STATIC_ROOT = BASE_DIR / "staticfiles"

STORAGES = {
    "default": {
        "BACKEND": "django.core.files.storage.FileSystemStorage",
    },
    "staticfiles": {
        "BACKEND": "whitenoise.storage.CompressedManifestStaticFilesStorage",
    },
}
```

O comando `collectstatic` será executado durante o build do backend no Render.

A pasta `staticfiles/` é gerada pelo Django e não precisa ser enviada ao GitHub.

### 3.4. CORS: comunicação entre frontend e backend

Como o frontend e o backend possuem domínios diferentes, é necessário autorizar a origem do frontend.

Adicione `corsheaders` ao `INSTALLED_APPS`:

```python
INSTALLED_APPS = [
    # Aplicativos Django existentes.

    "corsheaders",

    # Demais aplicativos existentes.
]
```

Adicione `CorsMiddleware` antes de `CommonMiddleware`:

```python
MIDDLEWARE = [
    "django.middleware.security.SecurityMiddleware",
    "whitenoise.middleware.WhiteNoiseMiddleware",
    "corsheaders.middleware.CorsMiddleware",

    # Demais middlewares existentes.
    "django.middleware.common.CommonMiddleware",
]
```

Configure a origem autorizada:

```python
CORS_ALLOWED_ORIGINS = [
    "https://monitoramento-hidrologico-fullstack-1.onrender.com",
]
```

O endereço deve corresponder ao domínio público do Static Site do frontend.

Se o domínio do frontend mudar, atualize essa configuração e publique novamente o backend.

**Diferença entre as configurações:**

- `DJANGO_ALLOWED_HOSTS`: define quais hostnames podem acessar o Django.
- `CORS_ALLOWED_ORIGINS`: define quais origens de navegador podem consumir a API.

O domínio do backend deve estar em `DJANGO_ALLOWED_HOSTS`. O domínio do frontend deve estar em `CORS_ALLOWED_ORIGINS`.

### 3.5. Configuração de testes

Durante a execução dos testes, o armazenamento de arquivos estáticos pode utilizar o backend simples para evitar erros de manifesto do WhiteNoise na renderização da Browsable API do DRF.

Se essa configuração já estiver presente no projeto, mantenha o import de `sys` no início do `settings.py`:

```python
import sys
```

E utilize a substituição somente durante os testes:

```python
if "test" in sys.argv:
    STORAGES["staticfiles"] = {
        "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
    }
```

Essa configuração não substitui o armazenamento de produção. O WhiteNoise continua sendo utilizado fora da execução dos testes.

## 4. Preparação do frontend

### 4.1. Variável de ambiente

O frontend utiliza `VITE_API_BASE_URL` para identificar o endereço base da API Django.

No desenvolvimento local, o arquivo `frontend/.env` deve conter:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
```

No arquivo `frontend/.env.example`, mantenha o mesmo nome de variável e um valor ilustrativo.

### 4.2. URL da API em produção

No Static Site do Render, configure:

| Key | Value |
|---|---|
| `VITE_API_BASE_URL` | `https://monitoramento-hidrologico-fullstack.onrender.com` |

A variável deve apontar para o backend, não para o frontend.

Não acrescente `/api` ao valor quando o código do frontend já adiciona esse caminho às requisições.

As variáveis `VITE_` são incorporadas ao código durante o build. Portanto, qualquer alteração exige uma nova compilação e publicação do frontend.

### 4.3. Gerar o build local

Na raiz do frontend:

```bash
cd frontend
npm install
npm run build
```

O Vite deve gerar:

```text
frontend/dist/
```

Essa pasta contém os arquivos estáticos que serão publicados pelo Render.

## 5. Validar o projeto antes da publicação

### 5.1. Validar o backend

Na pasta `backend/`, com o ambiente virtual ativo e sem `DATABASE_URL` definida:

```bash
unset DATABASE_URL

python manage.py check
python manage.py migrate
python manage.py test
python manage.py collectstatic --noinput
```

Verifique se os comandos terminam sem erros.

O `collectstatic` deve gerar a pasta `staticfiles/`.

### 5.2. Validar o frontend

Na pasta `frontend/`:

```bash
npm install
npm run build
```

Verifique se o build termina sem erros e se a pasta `dist/` foi criada.

### 5.3. Enviar as alterações ao GitHub

Volte à raiz do repositório:

```bash
cd ..
```

Confira as alterações:

```bash
git status
```

Adicione os arquivos modificados:

```bash
git add backend/ frontend/
```

Crie o commit:

```bash
git commit -m "Configura aplicação para deploy no Render"
```

Envie para a branch utilizada pelo Render:

```bash
git push origin main
```

Se estiver trabalhando em outra branch, envie essa branch e integre as alterações à branch conectada ao Render.

O Render só recebe as alterações que foram commitadas e enviadas ao GitHub.

## 6. Criar o PostgreSQL no Render

No Dashboard do Render:

1. Abra o workspace.
2. Selecione `New +`.
3. Escolha `PostgreSQL`.
4. Informe o nome do banco, por exemplo `monitoramento-hidrologico-db`.
5. Escolha a mesma região do Web Service.
6. Selecione o plano disponível adequado ao projeto.
7. Confirme a criação.
8. Aguarde o banco ficar disponível.

### 6.1. URLs de conexão

Na seção `Connect`, o Render disponibiliza duas URLs:

| URL | Utilização |
|---|---|
| Internal Database URL | Conexão do Web Service hospedado no Render |
| External Database URL | Conexão do computador local |

**Não confunda as URLs.**

O Web Service utiliza a URL interna quando está na mesma região do PostgreSQL. O computador local utiliza a URL externa para executar migrations e importar os dados.

## 7. Criar e configurar o Web Service

O Web Service executa o Django e disponibiliza os endpoints da API.

No Dashboard do Render:

1. Selecione `New +`.
2. Escolha `Web Service`.
3. Conecte a conta GitHub.
4. Selecione o repositório `monitoramento-hidrologico-fullstack`.
5. Escolha a branch que contém as alterações.
6. Selecione o runtime Python.

### 7.1. Configurações do serviço

Considerando que `manage.py` e `requirements.txt` estão dentro de `backend/`:

| Campo | Valor |
|---|---|
| Root Directory | `backend` |
| Build Command | `pip install -r requirements.txt && python manage.py collectstatic --noinput && python manage.py migrate` |
| Start Command | `gunicorn setup.wsgi:application` |

O `Root Directory` define a pasta de referência dos comandos. Por isso, os comandos não devem incluir novamente o prefixo `backend/`.

O comando `gunicorn setup.wsgi:application` corresponde ao módulo WSGI do projeto.

### 7.2. Variáveis de ambiente

Na seção `Environment` do Web Service, configure:

| Key | Value |
|---|---|
| `DJANGO_SECRET_KEY` | Chave secreta forte |
| `DJANGO_DEBUG` | `False` |
| `DJANGO_ALLOWED_HOSTS` | `monitoramento-hidrologico-fullstack.onrender.com` |
| `DATABASE_URL` | Internal Database URL do PostgreSQL |

O valor de `DJANGO_ALLOWED_HOSTS` deve conter somente o hostname do backend, sem `https://` e sem caminho.

Utilize o hostname real exibido no Dashboard caso o nome do serviço seja diferente.

A `DATABASE_URL` deve receber a Internal Database URL do PostgreSQL criado no Render. Não coloque a URL externa nessa variável do serviço.

### 7.3. Publicar o backend

Salve as configurações e crie o Web Service.

Acompanhe as seções `Events` e `Logs`.

Verifique se:

- As dependências foram instaladas.
- O `collectstatic` foi concluído.
- As migrations foram aplicadas.
- O Gunicorn iniciou sem erros.
- O serviço está com status `Live`.

Depois do primeiro deploy, anote a URL pública do backend.

## 8. Criar e configurar o Static Site

O frontend React é publicado separadamente do Django.

No Dashboard do Render:

1. Selecione `New +`.
2. Escolha `Static Site`.
3. Conecte o mesmo repositório GitHub.
4. Selecione a branch de publicação.

### 8.1. Configurações de publicação

| Campo | Valor |
|---|---|
| Root Directory | `frontend` |
| Build Command | `npm install && npm run build` |
| Publish Directory | `dist` |

O diretório `dist` é relativo ao Root Directory configurado.

### 8.2. Variável de ambiente

Na seção `Environment` do Static Site, adicione:

| Key | Value |
|---|---|
| `VITE_API_BASE_URL` | `https://monitoramento-hidrologico-fullstack.onrender.com` |

Utilize a URL pública real do Web Service.

Essa variável é utilizada durante a compilação do frontend.

### 8.3. Configurar rotas do React

Se a aplicação utiliza React Router, configure uma regra de Rewrite em `Redirects/Rewrites` para direcionar as rotas internas ao `index.html`.

| Campo | Valor |
|---|---|
| Source | `/*` |
| Destination | `/index.html` |
| Action | `Rewrite` |

Essa regra permite acessar e atualizar diretamente páginas como `/painel`, sem receber erro 404 do servidor estático.

### 8.4. Publicar o frontend

Salve as configurações e aguarde o build.

Verifique se:

- O comando de instalação terminou.
- O `npm run build` foi concluído.
- O diretório `dist` foi publicado.
- O serviço está com status `Live`.

## 9. Gerar e importar os dados no PostgreSQL

A carga inicial será executada no computador local utilizando a External Database URL.

Esse procedimento permite importar os dados sem depender do Shell do Render.

### 9.1. Gerar os arquivos CSV

No projeto, o script de geração de dados é `seed.py`.

Execute-o a partir da raiz do repositório, utilizando o caminho correspondente à estrutura atual do backend.

Na estrutura reorganizada, confirme se o arquivo está em `backend/api/scripts/seed.py` antes de executar:

```bash
python backend/api/scripts/seed.py
```

A geração dos CSVs não grava diretamente no PostgreSQL.

O procedimento original gerava:

```text
data/
├── stations.csv
└── observations.csv
```

Na estrutura atual, confirme o diretório de saída configurado no script e os caminhos utilizados pelo comando de importação.

### 9.2. Configurar a conexão externa

No Dashboard do Render:

1. Abra o serviço PostgreSQL.
2. Acesse `Connect`.
3. Copie a `External Database URL`.

No terminal local, entre na pasta `backend/` e ative o ambiente virtual.

Configure a variável na mesma sessão do terminal em que os comandos Django serão executados:

```bash
export DATABASE_URL='COLE_AQUI_A_EXTERNAL_DATABASE_URL'
```

**Cuidados com as credenciais:**

- Não publique a URL no GitHub.
- Não coloque a URL em arquivos versionados.
- Não envie prints que revelem usuário ou senha.
- Utilize aspas simples para preservar caracteres especiais.

### 9.3. Confirmar a conexão com PostgreSQL

Na pasta `backend/`, execute:

```bash
python manage.py shell -c "from django.db import connection; print(connection.vendor, connection.settings_dict.get('HOST'))"
```

O resultado deve indicar `postgresql` e o host do banco.

Não compartilhe a URL completa nem imprima a senha.

### 9.4. Aplicar migrations e importar os dados

Antes da importação, confirme que o Django está conectado ao PostgreSQL.

Execute:

```bash
python manage.py migrate
python manage.py import_csv
```

O comando `migrate` garante que as tabelas existem no banco remoto.

O comando `import_csv` lê os arquivos CSV e grava os registros no banco selecionado por `DATABASE_URL`.

Aguarde a conclusão da importação.

O importador atual utiliza `update_or_create()` por registro e envolve a carga em `transaction.atomic()`. A conexão externa pode apresentar latência, portanto a importação pode demorar.

Evite interromper o processo com `Ctrl+C`. Uma interrupção durante a transação pode provocar rollback da carga.

Na execução documentada originalmente, foram importadas 3 estações e 438 observações. Os totais podem variar conforme os arquivos utilizados e os registros já existentes.

### 9.5. Retornar ao SQLite local

Após concluir a importação:

```bash
unset DATABASE_URL
```

A configuração volta a utilizar SQLite, desde que o fallback esteja configurado no `settings.py`.

Para verificar se a variável está definida sem revelar seu conteúdo:

```bash
if [ -n "$DATABASE_URL" ]; then
    echo "DATABASE_URL configurada"
else
    echo "DATABASE_URL ausente"
fi
```

## 10. Criar o superusuário Django

Para criar o administrador no PostgreSQL de produção, configure temporariamente a conexão externa no terminal local.

Na pasta `backend/`, execute:

```bash
export DATABASE_URL='COLE_AQUI_A_EXTERNAL_DATABASE_URL'
```

Aplique as migrations, se necessário:

```bash
python manage.py migrate
```

Crie o superusuário:

```bash
python manage.py createsuperuser
```

Informe o nome de usuário, e-mail e senha solicitados.

O usuário será criado no PostgreSQL remoto selecionado pela variável `DATABASE_URL`.

Após concluir:

```bash
unset DATABASE_URL
```

A administração ficará disponível em:

```text
https://monitoramento-hidrologico-fullstack.onrender.com/admin/
```

Substitua o domínio pelo hostname real do backend, caso seja diferente.

## 11. Validar a publicação

### 11.1. Endereços dos serviços

| Serviço | Endereço |
|---|---|
| Frontend | `https://monitoramento-hidrologico-fullstack-1.onrender.com` |
| Backend | `https://monitoramento-hidrologico-fullstack.onrender.com` |

Esses são os domínios utilizados durante a configuração documentada. Se os endereços mudarem no Render, atualize as variáveis e configurações correspondentes.

### 11.2. Testar os endpoints

As rotas da API utilizam `trailing_slash=False`, portanto não devem receber barra final, exceto nas rotas de documentação que foram configuradas com barra final.

| Recurso | Endpoint |
|---|---|
| Estações | `/api/stations` |
| Resumo da estação | `/api/stations/EST-01/summary` |
| Série de nível | `/api/stations/EST-01/series?metric=level&hours=24` |
| Série de chuva | `/api/stations/EST-01/series?metric=rain&hours=24` |
| Swagger | `/api/docs/` |
| Schema OpenAPI | `/api/schema/` |
| Administração | `/admin/` |

Exemplo de endereço completo:

```text
https://monitoramento-hidrologico-fullstack.onrender.com/api/stations
```

### 11.3. Verificar o frontend

Acesse:

```text
https://monitoramento-hidrologico-fullstack-1.onrender.com
```

Teste:

- Página inicial.
- Painel de monitoramento.
- Listagem das estações.
- Indicadores de nível e chuva.
- Gráficos históricos.
- Navegação entre páginas.
- Atualização direta da rota `/painel`.

### 11.4. Verificar CORS

Abra as ferramentas de desenvolvedor do navegador (`F12`) e consulte a aba `Console`.

O frontend deve conseguir consumir a API sem apresentar:

```text
No 'Access-Control-Allow-Origin' header
```

Se o erro aparecer, confira:

1. Se `django-cors-headers` está no `requirements.txt`.
2. Se `corsheaders` está em `INSTALLED_APPS`.
3. Se `CorsMiddleware` está antes de `CommonMiddleware`.
4. Se `CORS_ALLOWED_ORIGINS` contém a origem exata do Static Site.
5. Se o backend foi publicado novamente após a alteração.
6. Se a variável `VITE_API_BASE_URL` aponta para o backend correto.

### 11.5. Verificar os dados

Uma resposta `200 OK` com `[]` significa que a API respondeu, mas não encontrou registros.

Nesse caso, verifique:

- Se a importação foi concluída.
- Se as tabelas possuem registros.
- Se o Web Service utiliza a Internal Database URL do mesmo PostgreSQL populado pela conexão externa.

Um erro 404 na raiz do backend (`/`) não significa necessariamente falha no deploy. Se não existir uma rota configurada para `/`, esse comportamento é esperado.

Teste diretamente `/api/stations` para verificar a API.

## 12. Solução de problemas

| Sintoma | Causa provável | Verificação |
|---|---|---|
| `404 Not Found` na raiz do backend | Não existe rota `/` | Testar `/api/stations` |
| `404` ao atualizar `/painel` | Regra SPA ausente | Configurar Rewrite para `/index.html` |
| `Failed to fetch` | Falha na comunicação com a API | Conferir URL, CORS e disponibilidade do backend |
| Erro de CORS | Origem não autorizada | Conferir `CORS_ALLOWED_ORIGINS` |
| `DisallowedHost` | Domínio ausente em `ALLOWED_HOSTS` | Corrigir `DJANGO_ALLOWED_HOSTS` |
| `No module named psycopg` | Driver PostgreSQL ausente | Adicionar `psycopg[binary]` ao `requirements.txt` |
| `gunicorn: command not found` | Gunicorn ausente | Adicionar `gunicorn` ao `requirements.txt` |
| CSS ou JS não carregam no Django | Arquivos estáticos não coletados ou servidos | Conferir WhiteNoise, `STATIC_ROOT`, `STORAGES` e `collectstatic` |
| API retorna `[]` | Banco vazio ou serviço conectado a outro banco | Conferir importação e conexão |
| Erro de conexão PostgreSQL | URL incorreta ou banco indisponível | Conferir `DATABASE_URL` |
| `No such table` | Migrations não aplicadas | Executar `python manage.py migrate` |
| Frontend continua usando localhost | Variável não incorporada no build | Conferir `VITE_API_BASE_URL` e republicar |
| CSV não encontrado | Script não executado ou caminho incorreto | Conferir o diretório de saída do `seed.py` e o caminho esperado pelo importador |
| `dbshell` não encontra `psql` | Cliente PostgreSQL ausente no computador | Instalar `postgresql-client` |

### 12.1. Verificar a variável DATABASE_URL

Para verificar se a variável está definida:

```bash
if [ -n "$DATABASE_URL" ]; then
    echo "DATABASE_URL configurada"
else
    echo "DATABASE_URL ausente"
fi
```

Para retornar ao SQLite local:

```bash
unset DATABASE_URL
```

A variável exportada no Bash permanece ativa naquela sessão do terminal. Ao abrir outro terminal, pode ser necessário configurá-la novamente.

### 12.2. Erro de arquivos estáticos durante os testes

Se os testes de renderização da Browsable API apresentarem erro semelhante a:

```text
ValueError: Missing staticfiles manifest entry
```

Confira se o backend de arquivos estáticos foi substituído pelo `StaticFilesStorage` durante a execução dos testes, conforme a seção 3.5.

Não remova a configuração de WhiteNoise utilizada em produção.

## 13. Fluxo de atualização da aplicação

Após modificar o código:

1. Realizar as alterações localmente.
2. Executar os testes do backend.
3. Executar o build do frontend.
4. Conferir as variáveis de ambiente.
5. Fazer commit e push para a branch conectada ao Render.
6. Acompanhar o deploy dos serviços afetados.
7. Validar os endpoints e a interface no navegador.

Exemplo:

```bash
git status
git add backend/ frontend/
git commit -m "chore: atualiza aplicação"
git push origin main
```

O Render executará um novo deploy automaticamente quando a integração com o GitHub estiver configurada para a branch enviada.

Alterações somente no frontend normalmente exigem novo deploy do Static Site. Alterações no backend exigem novo deploy do Web Service.

Se uma alteração no backend modificar a origem permitida pelo CORS, atualize também a configuração correspondente.

## 14. Checklist final de publicação

### Backend

- [ ] Dependências de produção adicionadas ao `requirements.txt`.
- [ ] `DATABASE_URL` configurada com fallback para SQLite.
- [ ] WhiteNoise configurado.
- [ ] `STATIC_ROOT` e `STORAGES` configurados.
- [ ] `DJANGO_SECRET_KEY` definida no Render.
- [ ] `DJANGO_DEBUG=False`.
- [ ] `DJANGO_ALLOWED_HOSTS` com o domínio do backend.
- [ ] `django-cors-headers` instalado.
- [ ] `CorsMiddleware` configurado corretamente.
- [ ] `CORS_ALLOWED_ORIGINS` com o domínio do frontend.
- [ ] Web Service publicado sem erros.
- [ ] Migrations aplicadas.
- [ ] PostgreSQL conectado.

### Banco de dados

- [ ] PostgreSQL criado no Render.
- [ ] Internal Database URL configurada no backend.
- [ ] External Database URL utilizada na carga local.
- [ ] Arquivos CSV gerados.
- [ ] Importação concluída.
- [ ] Registros conferidos no banco.
- [ ] Superusuário criado, se necessário.

### Frontend

- [ ] Static Site criado.
- [ ] Root Directory configurado como `frontend`.
- [ ] Build Command configurado.
- [ ] Publish Directory configurado como `dist`.
- [ ] `VITE_API_BASE_URL` aponta para o backend.
- [ ] Rewrite SPA configurado, se necessário.
- [ ] Frontend publicado sem erros.

### Validação final

- [ ] API de estações responde.
- [ ] Swagger abre corretamente.
- [ ] CORS permite o consumo da API.
- [ ] Painel carrega os dados.
- [ ] Gráficos e indicadores funcionam.
- [ ] Navegação e atualização das rotas funcionam.

## 15. Referências

- [Repositório do projeto](https://github.com/vitorhngo/monitoramento-hidrologico-fullstack)
- [Render: Deploy Django](https://render.com/docs/deploy-django)
- [Render: Static Sites](https://render.com/docs/static-sites)
- [Render: PostgreSQL](https://render.com/docs/databases)
- [Render: Environment Variables](https://render.com/docs/configure-environment-variables)
- [Django REST Framework](https://www.django-rest-framework.org/)
- [Vite](https://vite.dev/)

---

**Princípio operacional:** o frontend utiliza a URL pública do backend para consumir a API; o backend utiliza a URL interna do PostgreSQL no Render; e a carga inicial executada localmente utiliza a URL externa do mesmo banco.
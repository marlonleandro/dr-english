# Dr. English Backend

API de Dr. English construida con Python, FastAPI, Poetry, Pydantic, SQLAlchemy ORM, Alembic, PostgreSQL 16, psycopg, Azure OpenAI SDK y Gunicorn.

## Objetivo

El backend centraliza la logica que no debe vivir en el movil:

- Validacion de contratos de perfil del alumno.
- Persistencia de usuarios, perfiles, planes, sesiones, transcripciones, evaluaciones, feedback y recursos.
- Generacion inicial de planes de aprendizaje.
- Generacion de reportes de sesion.
- Preparacion de instrucciones para sesiones realtime.
- Proteccion de claves y llamadas a modelos de IA.
- Consumo de todos los LLMs desde Microsoft Foundry mediante `AzureOpenAI`, incluido en la libreria `openai`.
- Autenticacion JWT con access token y refresh token.
- Persistencia en PostgreSQL 16 usando la base `drenglish_db` y el usuario `drenglish_user`.
- SQLAlchemy ORM con pool de conexiones configurado sobre el driver `psycopg`.
- Migraciones versionadas con Alembic.
- Base opcional para cache/sesiones con Redis.

## Requisitos

- Python 3.11 o superior.
- Poetry 1.8 o superior.
- PostgreSQL 16.
- Alembic, instalado por Poetry.
- Docker y Docker Compose para ejecucion containerizada.

## Configuracion

Instalar Poetry si no esta disponible:

```bash
python -m pip install poetry
```

Instalar dependencias:

```bash
cd backend
python -m poetry install
```

Variables de entorno:

```bash
AZURE_OPENAI_API_KEY=replace_me
AZURE_OPENAI_API_VERSION=2024-10-21
AZURE_OPENAI_ENDPOINT=https://replace-me.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_NAME=dr-english-main
AZURE_OPENAI_MODEL=gpt-4o
AZURE_OPENAI_REALTIME_DEPLOYMENT_NAME=dr-english-realtime
AZURE_OPENAI_TRANSCRIPTION_DEPLOYMENT_NAME=dr-english-transcription
AZURE_OPENAI_TTS_DEPLOYMENT_NAME=dr-english-tts
AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME=dr-english-image
AZURE_OPENAI_TIMEOUT_SECONDS=60
AZURE_OPENAI_MAX_RETRIES=2
JWT_SECRET_KEY=change_me_in_production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_MINUTES=10080
API_PORT=3333
ENVIRONMENT=development
CORS_ORIGINS=http://localhost:8081,http://localhost:19006,http://localhost:3000
DATABASE_HOST=localhost
DATABASE_PORT=5432
DATABASE_NAME=drenglish_db
DATABASE_USER=drenglish_user
DATABASE_PASSWORD=replace_me
DATABASE_POOL_MIN_SIZE=1
DATABASE_POOL_MAX_SIZE=5
```

Puedes usar `backend/.env.example` como referencia. Si `AZURE_OPENAI_API_KEY` o `AZURE_OPENAI_ENDPOINT` no estan configurados, el endpoint realtime responde en modo `stub` para desarrollo.

Los nombres `AZURE_OPENAI_*_DEPLOYMENT_NAME` deben corresponder a deployments creados en Microsoft Foundry. El backend usa esos nombres como identificadores operativos; no llama directamente a modelos OpenAI publicos.

En produccion, cambia `JWT_SECRET_KEY` por un secreto largo y aleatorio. El password del usuario se guarda hasheado en `users.password` usando `bcrypt`; no se almacena el password en texto plano.

## Ejecucion local

Servidor de desarrollo:

```bash
cd backend
python -m poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 3333
```

Ejecutar migraciones:

```bash
cd backend
python -m poetry run alembic upgrade head
```

Crear una nueva revision de migracion:

```bash
cd backend
python -m poetry run alembic revision --autogenerate -m "describe change"
```

Health check:

```bash
curl http://localhost:3333/health
```

Documentacion interactiva:

```text
http://localhost:3333/docs
```

## Compilacion y verificacion

Validar sintaxis Python:

```bash
cd backend
python -m poetry run python -m compileall app test
```

Lint:

```bash
cd backend
python -m poetry run ruff check app test
```

Pruebas unitarias:

```bash
cd backend
python -m poetry run pytest
```

Las pruebas viven en `backend/test` y usan un repositorio fake para validar contratos HTTP sin depender de PostgreSQL.

## Despliegue con Docker

Construir y ejecutar solo la API:

```bash
cd backend
docker compose up --build api
```

Ejecutar API con PostgreSQL y Redis:

```bash
cd backend
docker compose --profile persistence up --build
```

En un volumen nuevo de PostgreSQL, Docker Compose monta `../database/schema.sql` en `docker-entrypoint-initdb.d` para inicializar las tablas.

La imagen ejecuta FastAPI con Gunicorn y workers Uvicorn:

```bash
gunicorn app.main:app --bind 0.0.0.0:3333 --workers 2 --worker-class uvicorn.workers.UvicornWorker --timeout 120
```

## Endpoints

- `GET /health`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /users`
- `GET /users/{user_id}`
- `PATCH /users/{user_id}`
- `PUT /users/{user_id}/learner-profile`
- `PUT /users/{user_id}/professional-profile`
- `GET /users/{user_id}/dashboard`
- `POST /learning-plan`
- `POST /learning-plans`
- `GET /learning-plans/{plan_id}`
- `GET /learning-plans/users/{user_id}/active`
- `POST /session/report`
- `POST /session/realtime`
- `POST /sessions`
- `PATCH /sessions/{session_id}/complete`
- `GET /sessions/users/{user_id}`
- `POST /sessions/{session_id}/transcripts`
- `POST /sessions/{session_id}/assessments`
- `POST /sessions/{session_id}/feedback`
- `GET /sessions/{session_id}/feedback`
- `GET /assessments/users/{user_id}/latest`
- `POST /resources`
- `GET /resources/users/{user_id}`

`POST /users` permite consumo anonimo para que la aplicacion movil registre usuarios nuevos. Despues del registro, el usuario debe hacer login y usar el access token para completar o actualizar su perfil.

Todos los endpoints, excepto `GET /health`, `POST /users`, `POST /auth/login` y `POST /auth/refresh`, requieren:

```http
Authorization: Bearer <accessToken>
```

Login:

```bash
curl -X POST http://localhost:3333/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@example.com\",\"password\":\"secret123\"}"
```

Registro anonimo:

```bash
curl -X POST http://localhost:3333/users \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@example.com\",\"password\":\"secret123\",\"displayName\":\"Ana\",\"learner\":{\"currentLevel\":\"A2\",\"targetLevel\":\"B2\"},\"professional\":{\"profession\":\"Software engineer\",\"roleTitle\":\"Backend developer\"}}"
```

Refresh:

```bash
curl -X POST http://localhost:3333/auth/refresh \
  -H "Content-Type: application/json" \
  -d "{\"refreshToken\":\"<refreshToken>\"}"
```

## Base de datos

El esquema PostgreSQL 16 vive en:

```text
../database/schema.sql
```

Aplicar el schema manualmente:

```bash
psql -U drenglish_user -d drenglish_db -f ../database/schema.sql
```

Para entornos nuevos se recomienda usar Alembic:

```bash
cd backend
python -m poetry run alembic upgrade head
```

Si la base ya fue creada manualmente con `schema.sql`, marca la migracion inicial como aplicada:

```bash
cd backend
python -m poetry run alembic stamp head
```

## Estructura de carpetas

```text
backend/
  README.md
  Dockerfile              Imagen productiva de la API.
  alembic.ini             Configuracion Alembic.
  docker-compose.yml      API, PostgreSQL y Redis.
  poetry.lock             Lockfile de dependencias.
  pyproject.toml          Dependencias Poetry y configuracion pytest.
  .env                    Variables locales.
  .env.example            Variables de entorno de referencia.
  app/
    main.py               Creacion de FastAPI, CORS, lifespan y routers.
    schemas.py            Modelos Pydantic y contratos HTTP.
    database.py           Engine SQLAlchemy y pool de conexiones.
    models.py             Modelos SQLAlchemy ORM.
    repository.py         Acceso ORM a tablas del schema.
    core/
      azure_openai.py     Cliente AzureOpenAI centralizado.
      security.py         Hashing de passwords y utilidades JWT.
      settings.py         Configuracion por entorno.
    routers/
      auth.py             Login y refresh JWT.
      assessments.py      Consulta de evaluaciones.
      learning_plan.py    Endpoint legacy de plan preview.
      learning_plans.py   Planes persistidos.
      resources.py        Recursos generados.
      session.py          Endpoints legacy de reporte y realtime.
      sessions.py         Sesiones, transcripciones, evaluaciones y feedback.
      users.py            Usuarios, perfiles y dashboard.
    services/
      assessment_service.py
      curriculum_service.py
      foundry_service.py  Mapa de deployments y acceso al cliente Foundry.
      realtime_service.py
  migrations/
    env.py                Configuracion de entorno Alembic.
    versions/             Migraciones versionadas.
  test/
    test_api.py           Pruebas unitarias con pytest.
```

## Notas de implementacion

- Los endpoints persistidos usan PostgreSQL mediante SQLAlchemy ORM en `app/repository.py`.
- Los endpoints legacy `/learning-plan`, `/session/report` y `/session/realtime` siguen disponibles para el frontend actual.
- Los endpoints legacy tambien estan protegidos con JWT.
- Toda integracion LLM debe pasar por `app/core/azure_openai.py` y `app/services/foundry_service.py`.
- La conexion real a realtime debe completarse dentro de `app/services/realtime_service.py` usando deployments de Azure OpenAI / Microsoft Foundry.

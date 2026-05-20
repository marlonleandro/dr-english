# Dr. English

Dr. English es una app movil para profesionales que quieren mejorar speaking y listening con un profesor IA personalizado por profesion, nivel, idioma nativo y hobbies.

## Estructura

- `frontend/mobile`: aplicacion React Native con Expo. Se ejecuta de forma independiente.
- `backend`: backend Python con FastAPI, Poetry y Gunicorn. Se ejecuta de forma independiente o con Docker.
- `backend/docker-compose.yml`: levanta el backend y deja perfiles opcionales para PostgreSQL y Redis.
- `database/schema.sql`: esquema PostgreSQL 16.
- `PLAN.md`: plan de producto, arquitectura y MVP.

## Frontend movil

```bash
cd frontend/mobile
npm install
npm run start
```

En Windows PowerShell, usa `npm.cmd` si la politica local bloquea `npm.ps1`:

```bash
npm.cmd install
npm.cmd run start
```

## Backend

El backend usa:

- FastAPI para la API HTTP.
- Poetry como gestor de dependencias.
- Pydantic para contratos de datos.
- Gunicorn con workers Uvicorn para produccion.
- Docker para ejecucion reproducible.

Instalacion local:

```bash
cd backend
poetry install
poetry run uvicorn app.main:app --reload --host 0.0.0.0 --port 3333
```

Ejecucion con Docker:

```bash
cd backend
docker compose up --build api
```


# Dr. English — Estado del Proyecto

Actualizado: 2026-05-18

---

## Resumen ejecutivo

El backend tiene infraestructura completa (FastAPI, PostgreSQL, JWT, Docker) y cubre las fases 0, 1, 2 y 3 completamente. Las fases 3 incluye integración real con Azure OpenAI para transcripción de audio, evaluación CEFR y generación de planes; con fallback automático a stubs cuando las credenciales no están configuradas. Las fases 4-7 están pendientes.

---

## Estado por fase

| Fase | Descripcion | Backend | Frontend |
|------|-------------|---------|----------|
| 0 | Definicion y arquitectura | Completo | Completo |
| 1 | Base tecnica | Completo | Parcial |
| 2 | Onboarding y perfil | Completo | Pendiente |
| 3 | Diagnostico inicial | **Completo** | Pendiente |
| 4 | Profesor por voz (realtime) | Stub | Pendiente |
| 5 | Progreso y reportes | Estructura lista | Pendiente |
| 6 | Recursos visuales | Estructura lista | Pendiente |
| 7 | Pulido y beta | No iniciado | No iniciado |

---

## Backend — detalle de implementacion

### Infraestructura (Fase 1) ✅

- FastAPI con lifespan, CORS, health endpoint (`GET /health`)
- Autenticacion JWT: access token (30 min) + refresh token (7 dias)
- PostgreSQL con SQLAlchemy (psycopg3), pool de conexiones configurable
- Migraciones Alembic (3 versiones aplicadas)
- Seguridad: bcrypt para passwords, JWT firmado con secreto configurable
- Dockerfile y docker-compose listos para produccion
- Poetry para gestion de dependencias
- Configuracion por variables de entorno via pydantic-settings

### Modelo de datos ✅

Todas las entidades del PLAN estan implementadas en `models.py`:

| Modelo | Tabla |
|--------|-------|
| User | `users` |
| LearnerProfile | `learner_profiles` |
| ProfessionalProfile | `professional_profiles` |
| LearnerInterest | `learner_interests` |
| LearningPlan | `learning_plans` |
| WeeklyModule | `weekly_modules` |
| Lesson | `lessons` |
| Session | `sessions` |
| Transcript | `transcripts` |
| Assessment | `assessments` |
| FeedbackItem | `feedback_items` |
| GeneratedResource | `generated_resources` |
| AudioAsset | `audio_assets` |
| AiModel | `ai_models` |

### API Endpoints

#### Auth (publico)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/auth/login` | Login con email/password → JWT tokens |
| POST | `/auth/refresh` | Renovar tokens con refresh token |

#### Users (mixto — registro publico, resto protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/users` | Registro completo con perfil, preferencias e intereses |
| GET | `/users/{id}` | Obtener perfil completo del usuario |
| PATCH | `/users/{id}` | Actualizar datos basicos del usuario |
| PUT | `/users/{id}/learner-profile` | Actualizar perfil pedagogico |
| PUT | `/users/{id}/professional-profile` | Actualizar perfil profesional |
| PUT | `/users/{id}/interests` | Reemplazar lista de intereses |
| POST | `/users/{id}/generate-plan` | Generar y persistir plan inicial desde el perfil |
| PATCH | `/users/{id}/password` | Cambiar password |
| GET | `/users/{id}/dashboard` | Perfil + plan activo + ultimo assessment + sesiones recientes |

#### Transcribe (protegido) — Fase 3
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/transcribe` | Transcribir archivo de audio (webm, mp4, mp3, wav, ogg) via Azure OpenAI |

#### Learning Plans (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/learning-plans` | Crear plan manualmente con modulos |
| GET | `/learning-plans/{id}` | Obtener plan por ID |
| GET | `/learning-plans/users/{id}/active` | Obtener plan activo del usuario |

#### Sessions (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/sessions` | Iniciar sesion |
| PATCH | `/sessions/{id}/complete` | Marcar sesion como completada |
| GET | `/sessions/users/{id}` | Listar sesiones del usuario (paginado) |
| POST | `/sessions/{id}/transcripts` | Guardar transcripcion de sesion |
| POST | `/sessions/{id}/assessments` | Guardar evaluacion CEFR de sesion |
| POST | `/sessions/{id}/feedback` | Guardar item de feedback de sesion |
| GET | `/sessions/{id}/feedback` | Listar feedback de una sesion |
| POST | `/sessions/{id}/diagnose` | **Fase 3**: Orquesta transcript → CEFR → plan |

#### Assessments (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| GET | `/assessments/users/{id}/latest` | Obtener ultimo assessment del usuario |

#### Resources (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/resources` | Guardar recurso generado (imagen, audio, etc.) |
| GET | `/resources/users/{id}` | Listar recursos del usuario (paginado) |

#### Legacy (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/learning-plan` | Genera plan sin persistir (stub, compatibilidad frontend) |
| POST | `/session/report` | Genera reporte de sesion (stub hardcodeado) |
| POST | `/session/realtime` | Crea sesion realtime (stub, sin llamada real a Azure aun) |

---

### Servicios de IA — estado

| Servicio | Archivo | Estado |
|----------|---------|--------|
| `TranscriptionService` | `services/transcription_service.py` | ✅ Real — llama a Azure OpenAI transcription; fallback stub si no configurado |
| `AssessmentService` (CEFR real) | `services/assessment_service.py` | ✅ Real — `evaluate_cefr()` usa chat completion con JSON mode; fallback stub |
| `CurriculumService` (plan con IA) | `services/curriculum_service.py` | ✅ Real — `generate_plan_with_ai()` usa chat completion con JSON mode; fallback rule-based |
| `TutorSessionService` (realtime) | `services/realtime_service.py` | ⚠️ Stub — construye prompt pero sin llamada real a Azure Realtime API |
| `FeedbackService` | — | 🔴 No existe como servicio autonomo (pendiente Fase 4) |
| `ImageResourceService` | — | 🔴 No existe (pendiente Fase 6) |

### Clientes Azure OpenAI

- `get_azure_openai_client()` — cliente sincrono (`AzureOpenAI`), para uso en contextos sync
- `get_async_azure_openai_client()` — cliente asincrono (`AsyncAzureOpenAI`), usado por todos los servicios de Fase 3

### Flujo diagnostico completo (Fase 3)

```
POST /sessions/{id}/diagnose
  │
  ├─ 1. Resuelve transcript: payload.transcriptText o ultima transcript guardada en DB
  ├─ 2. Carga perfil completo del usuario (learner + professional + interests)
  ├─ 3. evaluate_cefr(transcript, profile) → AssessmentCreate
  │      └─ Si Azure configurado: chat completion con JSON mode → CEFR real
  │      └─ Si no configurado: stub con scores por defecto
  ├─ 4. Persiste Assessment en DB
  ├─ 5. generate_plan_with_ai(profile, assessment) → LearningPlanCreate
  │      └─ Si Azure configurado: chat completion con JSON mode → plan personalizado
  │      └─ Si no configurado: rule-based plan (generate_plan_for_profile)
  ├─ 6. Persiste LearningPlan en DB (desactiva planes anteriores)
  └─ 7. Retorna { assessment, plan, isStub }
```

---

## Proximos pasos (Fase 4 — Profesor por voz)

1. Implementar llamada real al Azure Realtime API en `realtime_service.py`:
   - Crear token efimero para sesion WebRTC/WebSocket
   - Retornar `client_secret` firmado al frontend
2. Agregar `build_tutor_instructions_from_db_profile(profile_dict)` que use el perfil DB en lugar del legacy `LearnerProfile`
3. Implementar `FeedbackService` para generar correcciones post-sesion via `gpt-5.2`
4. Actualizar `POST /session/realtime` para soportar el nuevo flujo con DB profile

---

## Variables de entorno requeridas

```env
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=...
AZURE_OPENAI_DEPLOYMENT_NAME=...
AZURE_OPENAI_REALTIME_DEPLOYMENT_NAME=...
AZURE_OPENAI_TRANSCRIPTION_DEPLOYMENT_NAME=...
AZURE_OPENAI_TTS_DEPLOYMENT_NAME=...
AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME=...
JWT_SECRET_KEY=...
DATABASE_HOST=...
DATABASE_NAME=drenglish_db
DATABASE_USER=drenglish_user
DATABASE_PASSWORD=...
```

Actualizado: 2026-05-18

---

## Resumen ejecutivo

El backend esta operativo con infraestructura completa (FastAPI, PostgreSQL, JWT, Docker) y el ciclo de dato completo de un usuario: registro, perfil, plan de aprendizaje, sesiones, transcripciones, evaluaciones y recursos. Las fases 0, 1 y 2 estan completas en el backend. Las fases 3-7 requieren integrar los modelos de Azure OpenAI (actualmente en stub).

---

## Estado por fase

| Fase | Descripcion | Backend | Frontend |
|------|-------------|---------|----------|
| 0 | Definicion y arquitectura | Completo | Completo |
| 1 | Base tecnica | Completo | Parcial |
| 2 | Onboarding y perfil | **Completo** | Pendiente |
| 3 | Diagnostico inicial | Stub | Pendiente |
| 4 | Profesor por voz (realtime) | Stub | Pendiente |
| 5 | Progreso y reportes | Estructura lista | Pendiente |
| 6 | Recursos visuales | Estructura lista | Pendiente |
| 7 | Pulido y beta | No iniciado | No iniciado |

---

## Backend — detalle de implementacion

### Infraestructura (Fase 1) ✅

- FastAPI con lifespan, CORS, health endpoint (`GET /health`)
- Autenticacion JWT: access token (30 min) + refresh token (7 dias)
- PostgreSQL con SQLAlchemy (psycopg3), pool de conexiones configurable
- Migraciones Alembic (3 versiones aplicadas)
- Seguridad: bcrypt para passwords, JWT firmado con secreto configurable
- Dockerfile y docker-compose listos para produccion
- Poetry para gestion de dependencias
- Configuracion por variables de entorno via pydantic-settings

### Modelo de datos ✅

Todas las entidades del PLAN estan implementadas en `models.py`:

| Modelo | Tabla |
|--------|-------|
| User | `users` |
| LearnerProfile | `learner_profiles` |
| ProfessionalProfile | `professional_profiles` |
| LearnerInterest | `learner_interests` |
| LearningPlan | `learning_plans` |
| WeeklyModule | `weekly_modules` |
| Lesson | `lessons` |
| Session | `sessions` |
| Transcript | `transcripts` |
| Assessment | `assessments` |
| FeedbackItem | `feedback_items` |
| GeneratedResource | `generated_resources` |
| AudioAsset | `audio_assets` |
| AiModel | `ai_models` |

### API Endpoints

#### Auth (publico)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/auth/login` | Login con email/password → JWT tokens |
| POST | `/auth/refresh` | Renovar tokens con refresh token |

#### Users (mixto — registro publico, resto protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/users` | Registro completo con perfil, preferencias e intereses |
| GET | `/users/{id}` | Obtener perfil completo del usuario |
| PATCH | `/users/{id}` | Actualizar datos basicos del usuario |
| PUT | `/users/{id}/learner-profile` | Actualizar perfil pedagogico |
| PUT | `/users/{id}/professional-profile` | Actualizar perfil profesional |
| PUT | `/users/{id}/interests` | Reemplazar lista de intereses *(nuevo — Fase 2)* |
| POST | `/users/{id}/generate-plan` | Generar y persistir plan inicial desde el perfil *(nuevo — Fase 2)* |
| PATCH | `/users/{id}/password` | Cambiar password *(nuevo — Fase 2)* |
| GET | `/users/{id}/dashboard` | Perfil + plan activo + ultimo assessment + sesiones recientes |

#### Learning Plans (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/learning-plans` | Crear plan manualmente con modulos |
| GET | `/learning-plans/{id}` | Obtener plan por ID |
| GET | `/learning-plans/users/{id}/active` | Obtener plan activo del usuario |

#### Sessions (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/sessions` | Iniciar sesion |
| PATCH | `/sessions/{id}/complete` | Marcar sesion como completada |
| GET | `/sessions/users/{id}` | Listar sesiones del usuario (paginado) |
| POST | `/sessions/{id}/transcripts` | Guardar transcripcion de sesion |
| POST | `/sessions/{id}/assessments` | Guardar evaluacion CEFR de sesion |
| POST | `/sessions/{id}/feedback` | Guardar item de feedback de sesion |

#### Assessments (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| GET | `/assessments/users/{id}/latest` | Obtener ultimo assessment del usuario |

#### Resources (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/resources` | Guardar recurso generado (imagen, audio, etc.) |
| GET | `/resources/users/{id}` | Listar recursos del usuario (paginado) |

#### Legacy (protegido)
| Metodo | Ruta | Descripcion |
|--------|------|-------------|
| POST | `/learning-plan` | Genera plan sin persistir (stub, para compatibilidad con frontend actual) |
| POST | `/session/report` | Genera reporte de sesion (stub hardcodeado) |
| POST | `/session/realtime` | Crea sesion realtime (stub — sin llamada real a Azure aun) |

---

### Servicios de IA — estado

| Servicio | Archivo | Estado |
|----------|---------|--------|
| `curriculum_service` | `services/curriculum_service.py` | Stub rule-based. `generate_plan_for_profile` usa el perfil DB para generar plan personalizado sin IA |
| `realtime_service` | `services/realtime_service.py` | Construye prompt del tutor correctamente. Sin llamada real a Azure Realtime API |
| `assessment_service` | `services/assessment_service.py` | Stub hardcodeado. Scores y feedback ficticios |
| `foundry_service` | `services/foundry_service.py` | Mapeo de deployments desde settings. Cliente Azure OpenAI instanciado pero no usado |
| `TranscriptionService` | — | No existe. Pendiente Fase 3 |
| `FeedbackService` | — | No existe como servicio autonomo. Pendiente Fase 3/4 |
| `ImageResourceService` | — | No existe. Pendiente Fase 6 |

---

## Proximos pasos (Fase 3 — Diagnostico)

1. Implementar `TranscriptionService` usando `gpt-4o-transcribe` via Azure Foundry
2. Implementar evaluacion CEFR real en `assessment_service` usando `gpt-5.2`
3. Reemplazar el stub de `curriculum_service.generate_plan_for_profile` con llamada a Azure OpenAI
4. Crear endpoint `POST /sessions/{id}/diagnose` que orqueste: transcripcion → evaluacion → generacion de plan inicial
5. Agregar migracion Alembic si se requieren cambios de esquema

---

## Variables de entorno requeridas

```env
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=...
AZURE_OPENAI_DEPLOYMENT_NAME=...
AZURE_OPENAI_REALTIME_DEPLOYMENT_NAME=...
AZURE_OPENAI_TRANSCRIPTION_DEPLOYMENT_NAME=...
AZURE_OPENAI_TTS_DEPLOYMENT_NAME=...
AZURE_OPENAI_IMAGE_DEPLOYMENT_NAME=...
JWT_SECRET_KEY=...
DATABASE_HOST=...
DATABASE_NAME=drenglish_db
DATABASE_USER=drenglish_user
DATABASE_PASSWORD=...
```

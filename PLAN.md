# Plan del Proyecto: App Movil de Ingles Conversacional para Profesionales

Fecha de creacion: 2026-05-17

## 1. Vision del producto

Crear una aplicacion movil en React Native para profesionales con ingles basico que necesitan mejorar fluidez oral, escucha activa y confianza al hablar sobre temas reales de su profesion y sus intereses personales.

La experiencia central sera un profesor de ingles "cuasi humano": empatico, paciente, conversacional, personalizado por perfil profesional y capaz de corregir errores sin intimidar al alumno. El profesor debe hablar principalmente en ingles, pero puede usar el idioma nativo del estudiante cuando detecte frustracion, bloqueo, cansancio, baja confianza o cuando el usuario lo solicite.

## 2. Usuario objetivo

Profesionales adultos con nivel A1-B1 que:

- Necesitan hablar ingles en reuniones, entrevistas, soporte tecnico, ventas, presentaciones o conversaciones de trabajo.
- Tienen miedo de equivocarse o sienten verguenza al hablar.
- Requieren practica frecuente, personalizada y de baja friccion.
- Quieren medir su avance con una referencia clara como CEFR: A1, A2, B1, B2, C1, C2.

## 3. Objetivos principales

- Mejorar speaking: pronunciacion, fluidez, estructura de frases, vocabulario profesional y seguridad.
- Mejorar listening: comprension de conversaciones reales, acentos, velocidad natural y vocabulario tecnico.
- Personalizar las sesiones segun profesion, edad, idioma nativo, nivel, objetivos, hobbies y contexto laboral.
- Crear un programa evolutivo con diagnostico inicial, plan semanal, sesiones guiadas y evaluaciones periodicas.
- Usar modelos especializados de IA para voz en tiempo real, transcripcion, razonamiento pedagogico, texto a voz e imagenes educativas.
- Medir progreso con rubricas alineadas a CEFR y reportes comprensibles para el usuario.

## 4. Alcance del MVP

El MVP debe incluir:

- Onboarding con perfil del alumno.
- Diagnostico inicial de speaking y listening.
- Generacion automatica de plan de aprendizaje.
- Profesor conversacional por voz.
- Sesiones tematicas segun profesion y hobbies.
- Correcciones empaticas en tiempo real o al final de cada bloque.
- Explicacion de errores en idioma nativo cuando sea pedagogicamente necesario.
- Evaluacion de progreso por nivel CEFR estimado.
- Historial de sesiones y metricas basicas.
- Recursos visuales simples generados por IA cuando ayuden a explicar vocabulario, situaciones o escenarios.
- Backend Python con FastAPI para proteger claves, validar contratos y orquestar modelos de IA.
- Gestion de dependencias del backend con Poetry.
- Ejecucion productiva del backend con Gunicorn y workers Uvicorn.
- Dockerfile y docker-compose.yml para levantar el backend de forma reproducible.

Queda fuera del MVP:

- Certificacion oficial.
- Comunidad social.
- Marketplace de profesores humanos.
- Soporte offline completo.
- Multiples profesores/personas desde el primer lanzamiento.

## 5. Informacion que debe recopilar el onboarding

Datos personales y pedagogicos:

- Nombre o alias.
- Edad.
- Idioma nativo.
- Pais o region.
- Nivel percibido de ingles.
- Experiencia previa aprendiendo ingles.
- Nivel objetivo.
- Tiempo disponible por semana.
- Preferencia de correccion: inmediata, suave, al final, o mixta.

Datos profesionales:

- Profesion.
- Industria.
- Rol actual.
- Tareas frecuentes en ingles.
- Situaciones objetivo: reuniones, entrevistas, presentaciones, llamadas, soporte, negociacion, investigacion, documentacion tecnica.
- Vocabulario tecnico relevante.

Intereses personales:

- Hobbies.
- Temas favoritos.
- Temas que no desea tratar.
- Estilo deseado del profesor: calmado, energico, directo, muy paciente, desafiante.

## 6. Experiencia de aprendizaje

### 6.1 Diagnostico inicial

El usuario completa una conversacion guiada de 5 a 8 minutos:

- Presentacion personal.
- Preguntas sobre su profesion.
- Escenario laboral simple.
- Ejercicio corto de listening.
- Resumen oral de una idea.

La IA evalua:

- Fluidez.
- Pronunciacion aproximada.
- Gramatica.
- Vocabulario.
- Comprension auditiva.
- Capacidad de sostener conversacion.
- Confianza y nivel de ansiedad aparente.

Resultado:

- Nivel CEFR estimado.
- Fortalezas.
- Errores prioritarios.
- Plan inicial de 2 a 4 semanas.

### 6.2 Programa evolutivo

El programa se ajusta semanalmente segun rendimiento. Cada semana debe incluir:

- Objetivo de speaking.
- Objetivo de listening.
- Vocabulario profesional.
- Microhabilidad gramatical.
- Escenario laboral.
- Conversacion libre sobre hobby o interes personal.
- Evaluacion corta.

Ejemplo para un ingeniero de software A2:

- Semana 1: presentarse como desarrollador y explicar responsabilidades.
- Semana 2: describir bugs, prioridades y bloqueos.
- Semana 3: participar en una daily meeting.
- Semana 4: explicar una decision tecnica sencilla.

### 6.3 Sesion conversacional

Cada sesion debe tener esta estructura:

1. Check-in emocional breve: energia, confianza, cansancio.
2. Calentamiento oral facil.
3. Conversacion principal en ingles.
4. Correcciones suaves durante la conversacion.
5. Explicacion puntual en idioma nativo si hay frustracion o confusion.
6. Practica de repeticion o reformulacion.
7. Resumen final con 3 mejoras concretas.
8. Tarea corta para la siguiente sesion.

## 7. Comportamiento del profesor IA

El profesor debe:

- Ser empatico, claro y alentador.
- Corregir sin interrumpir demasiado.
- Evitar tono escolar rigido.
- Adaptar velocidad, vocabulario y complejidad al nivel del alumno.
- Usar ejemplos del trabajo real del usuario.
- Usar hobbies para hacer practica menos intimidante.
- Detectar frustracion mediante senales de texto, pausas, respuestas cortas o autoevaluacion.
- Preguntar periodicamente: "Quieres que te lo explique en espanol?" o en el idioma nativo correspondiente.
- Volver al ingles gradualmente despues de explicar en idioma nativo.

Regla pedagogica clave:

- Ingles por defecto.
- Idioma nativo solo para desbloquear comprension, explicar errores importantes, reducir ansiedad o confirmar instrucciones.

## 8. Modelos de IA propuestos

Seleccion basada en documentacion oficial revisada el 2026-05-17.

### 8.1 Conversacion de voz en tiempo real

Modelo principal:

- `gpt-realtime`

Uso:

- Profesor de voz con baja latencia.
- Entrada y salida de audio.
- Conversaciones naturales speech-to-speech.

Alternativa de costo:

- `gpt-realtime-mini`

### 8.2 Transcripcion y analisis posterior

Modelos:

- `gpt-4o-transcribe`
- `gpt-4o-mini-transcribe`
- `gpt-4o-transcribe-diarize` cuando se requiera identificar hablantes.

Uso:

- Transcribir sesiones.
- Analizar errores de speaking.
- Generar reportes.
- Evaluar progreso.

### 8.3 Texto, razonamiento pedagogico y planificacion

Modelo principal:

- `gpt-5.2`

Uso:

- Crear planes personalizados.
- Evaluar respuestas.
- Generar rubricas.
- Producir feedback pedagogico.
- Adaptar dificultad.

Alternativas:

- `gpt-5-mini` para tareas de menor costo.
- `gpt-5.2-pro` para evaluaciones complejas o calibracion de rubricas.

### 8.4 Texto a voz

Modelo:

- `gpt-4o-mini-tts`

Uso:

- Generar audios de practica.
- Reproducir frases modelo.
- Crear ejercicios de listening fuera de sesiones en tiempo real.

### 8.5 Imagenes educativas

Modelo:

- `gpt-image-1.5`

Uso:

- Generar escenas laborales.
- Crear tarjetas visuales de vocabulario.
- Mostrar diagramas situacionales.
- Crear imagenes para ejercicios de descripcion oral.

Alternativa de costo:

- `gpt-image-1-mini`

## 9. Arquitectura tecnica propuesta

### 9.1 Frontend movil

Stack recomendado:

- React Native con Expo.
- TypeScript.
- Expo Router para navegacion.
- Zustand o Redux Toolkit para estado global.
- React Query para sincronizacion con backend.
- NativeWind o StyleSheet con tokens propios para UI.
- `expo-av` o libreria equivalente para reproduccion de audio.
- WebRTC o modulo compatible para sesiones realtime.

Pantallas principales:

- Onboarding.
- Diagnostico.
- Home del plan.
- Sesion con profesor.
- Reporte de sesion.
- Progreso CEFR.
- Perfil y preferencias.

### 9.2 Backend

Stack recomendado:

- Python con FastAPI.
- Poetry como gestor de dependencias.
- Gunicorn con workers Uvicorn para produccion.
- PostgreSQL para datos principales.
- Redis para sesiones temporales y colas ligeras.
- Storage compatible con S3 para audios, imagenes y reportes.
- SQLAlchemy o SQLModel como ORM cuando se active persistencia.

Responsabilidades:

- Gestionar usuarios y perfiles.
- Crear tokens efimeros para sesiones realtime.
- Guardar transcripciones y metricas.
- Orquestar llamadas a modelos.
- Ejecutar evaluaciones asincronas.
- Generar planes semanales.
- Proteger claves API.

### 9.3 Servicios IA

Separar la logica en modulos:

- `TutorSessionService`: voz en tiempo real.
- `TranscriptionService`: transcripciones y diarizacion.
- `AssessmentService`: evaluacion CEFR y progreso.
- `CurriculumService`: plan evolutivo.
- `FeedbackService`: correcciones y explicaciones.
- `ImageResourceService`: generacion de recursos visuales.

## 10. Modelo de datos inicial

Entidades principales:

- `User`
- `LearnerProfile`
- `ProfessionalProfile`
- `LearningGoal`
- `LearningPlan`
- `WeeklyModule`
- `Lesson`
- `Session`
- `Transcript`
- `FeedbackItem`
- `Assessment`
- `CefrEstimate`
- `GeneratedResource`

Campos clave de `Assessment`:

- `cefrLevel`
- `fluencyScore`
- `pronunciationScore`
- `grammarScore`
- `vocabularyScore`
- `listeningScore`
- `interactionScore`
- `confidenceScore`
- `evidence`
- `nextActions`

## 11. Evaluacion CEFR y progreso

La app no debe afirmar que emite una certificacion oficial. Debe comunicar:

- "Nivel estimado alineado a CEFR".
- "Evaluacion orientativa".
- "No reemplaza examenes oficiales".

Rubricas sugeridas:

- A1: frases simples, presentacion basica, comprension lenta.
- A2: conversaciones rutinarias, necesidades simples, vocabulario limitado.
- B1: comunica experiencias, opiniones simples y situaciones laborales basicas.
- B2: participa con mayor fluidez en temas tecnicos y discusiones abstractas moderadas.
- C1: comunica ideas complejas con precision, flexibilidad y buen control.
- C2: dominio cercano a nativo en contextos complejos.

Metricas por sesion:

- Palabras por minuto.
- Longitud media de respuesta.
- Pausas largas.
- Repeticiones.
- Errores recurrentes.
- Porcentaje de reformulaciones correctas.
- Comprension de instrucciones.
- Capacidad de reparar errores.

## 12. Seguridad, privacidad y confianza

Consideraciones obligatorias:

- Consentimiento explicito para grabar audio.
- Opcion de borrar historial y audios.
- Cifrado en transito y en reposo.
- Minimizar almacenamiento de audio crudo.
- Guardar transcripciones solo si son necesarias.
- No usar datos sensibles para entrenamiento sin consentimiento explicito.
- Controles para temas que el usuario no desea tratar.
- Moderacion de contenido y respuestas seguras.
- Transparencia: el profesor es IA, no humano.

## 13. UX y tono visual

La interfaz debe sentirse profesional, calmada y confiable:

- Nada infantil.
- Nada excesivamente academico.
- Enfoque en practica real y progreso.
- Indicadores claros de nivel y avance.
- Boton de voz como accion central.
- Feedback breve y accionable.
- Reportes con lenguaje amable.

Principios:

- El usuario nunca debe sentirse juzgado.
- Las correcciones deben sonar como ayuda, no como examen.
- El progreso debe mostrarse en pequenas victorias.

## 14. Roadmap por fases

### Fase 0: Definicion

- Validar perfiles objetivo.
- Definir rubrica CEFR inicial.
- Definir prompts del profesor.
- Definir politicas de idioma nativo.
- Definir arquitectura y costos esperados.

### Fase 1: Base tecnica

- Crear proyecto React Native.
- Crear backend FastAPI con Poetry.
- Configurar autenticacion.
- Implementar base de datos.
- Configurar integracion OpenAI desde backend.
- Crear estructura de navegacion.

### Fase 2: Onboarding y perfil

- Formularios de perfil.
- Guardado de preferencias.
- Generacion de perfil pedagogico.
- Pantalla inicial del plan.

### Fase 3: Diagnostico

- Flujo de entrevista inicial.
- Grabacion o conversacion de voz.
- Transcripcion.
- Evaluacion inicial CEFR.
- Generacion del primer plan.

### Fase 4: Profesor por voz

- Sesion realtime.
- Manejo de turnos.
- Prompt del profesor personalizado.
- Correcciones en sesion.
- Cambio controlado a idioma nativo.
- Resumen final.

### Fase 5: Progreso y reportes

- Historial de sesiones.
- Grafica de progreso.
- Errores recurrentes.
- Nivel CEFR estimado.
- Recomendaciones semanales.

### Fase 6: Recursos visuales

- Generacion de imagenes para escenarios.
- Tarjetas visuales de vocabulario.
- Ejercicios de descripcion.

### Fase 7: Pulido y beta

- Pruebas con usuarios reales.
- Ajuste de rubricas.
- Optimizacion de latencia.
- Optimizacion de costos.
- Mejoras de UX.

## 15. Backlog inicial

Prioridad alta:

- Crear app base React Native.
- Crear backend seguro para llamadas OpenAI.
- Implementar onboarding.
- Implementar diagnostico inicial.
- Implementar profesor conversacional por voz.
- Guardar transcripciones.
- Generar feedback de sesion.
- Mostrar plan semanal.

Prioridad media:

- Reportes CEFR.
- Recursos visuales.
- Ejercicios de listening asincronos.
- Personalizacion avanzada por profesion.
- Deteccion de frustracion.

Prioridad baja:

- Multiples voces del profesor.
- Modo entrevista laboral.
- Modo presentacion tecnica.
- Integracion con calendario.
- Exportacion de reportes.

## 16. Riesgos principales

- Latencia de audio en React Native.
- Costos altos si todas las sesiones usan modelos realtime premium.
- Evaluacion CEFR imprecisa si no se calibra con muestras suficientes.
- Exceso de correcciones puede reducir confianza.
- Privacidad de audios y datos profesionales.
- Dependencia fuerte de conectividad.

Mitigaciones:

- Usar realtime solo durante sesiones activas.
- Usar modelos mini para tareas asincronas o de bajo riesgo.
- Calibrar rubricas con ejemplos.
- Dar control al usuario sobre intensidad de correccion.
- Procesar y borrar audio crudo cuando sea posible.
- Cachear planes y ejercicios.

## 17. Criterios de exito del MVP

- El usuario completa onboarding en menos de 5 minutos.
- El usuario puede tener una sesion de voz de al menos 5 minutos sin friccion grave.
- La app genera un plan personalizado coherente.
- El feedback final es especifico, amable y accionable.
- El usuario entiende su nivel CEFR estimado.
- El sistema adapta temas a profesion y hobbies.
- El profesor sabe cuando usar el idioma nativo sin abusar de el.

## 18. Fuentes tecnicas consultadas

- OpenAI Realtime API: https://platform.openai.com/docs/guides/realtime
- OpenAI realtime models prompting: https://platform.openai.com/docs/guides/realtime-models-prompting
- OpenAI speech to text: https://platform.openai.com/docs/guides/speech-to-text
- OpenAI text to speech: https://platform.openai.com/docs/guides/text-to-speech
- OpenAI image generation: https://platform.openai.com/docs/guides/image-generation
- OpenAI latest model guide: https://platform.openai.com/docs/guides/latest-model

## 19. Proximo paso recomendado

Crear la estructura inicial del proyecto con:

- App React Native en Expo.
- Backend Python con FastAPI, Poetry y Gunicorn.
- Base de datos PostgreSQL.
- Variables de entorno.
- Pantallas base.
- Primer flujo de onboarding.
- Primer contrato de API para perfil del alumno.

# Dr. English Frontend

Aplicacion movil de Dr. English construida con React Native, Expo, TypeScript y Expo Router.

## Objetivo

El frontend ofrece la experiencia principal del alumno:

- Onboarding de perfil profesional y pedagogico.
- Vista del plan de aprendizaje personalizado.
- Simulacion inicial de sesion de voz con el profesor IA.
- Reporte de sesion con metricas y feedback.
- Conexion preparada contra la API del backend mediante `API_BASE_URL`.

## Requisitos

- Node.js 22 o superior.
- npm 10 o superior.
- Expo CLI via `npx expo`.
- Android Studio, Xcode o Expo Go para pruebas moviles.

En Windows PowerShell, si `npm` esta bloqueado por politicas de ejecucion, usa `npm.cmd`.

## Configuracion

Desde `frontend/mobile`:

```bash
npm install
```

Variables de entorno usadas por Expo:

```bash
API_BASE_URL=http://localhost:3333
```

Puedes definirla en tu entorno local antes de ejecutar Expo. En desarrollo, si la API no responde, la app usa datos mock para mantener el flujo navegable.

## Ejecucion local

```bash
cd frontend/mobile
npm run start
```

Comandos disponibles:

```bash
npm run start
npm run android
npm run ios
npm run web
```

## Compilacion y verificacion

Typecheck:

```bash
cd frontend/mobile
npm run typecheck
```

Export web:

```bash
cd frontend/mobile
npm run build
```

El build genera `frontend/mobile/dist`.

## Despliegue

Opciones recomendadas:

- Mobile preview: Expo Go o development build.
- Android/iOS productivo: EAS Build.
- Web: servir el contenido generado en `dist` desde un hosting estatico.

Antes de un despliegue productivo:

- Configurar `API_BASE_URL` apuntando al backend real.
- Revisar permisos de microfono en `app.json`.
- Sustituir la sesion de voz simulada por integracion realtime con la API.

## Estructura de carpetas

```text
frontend/
  README.md
  mobile/
    app/                 Rutas y pantallas de Expo Router.
    src/
      components/        Componentes reutilizables de UI.
      data/              Datos mock y generadores de vista previa.
      services/          Cliente HTTP hacia el backend.
      state/             Estado compartido de aprendizaje.
      theme/             Tokens visuales.
      types/             Tipos de dominio.
    app.json             Configuracion Expo.
    babel.config.js      Configuracion Babel.
    package.json         Dependencias y scripts del frontend.
    tsconfig.json        Configuracion TypeScript.
```

## Scripts principales

- `npm run start`: inicia Expo.
- `npm run typecheck`: valida TypeScript.
- `npm run build`: exporta la version web.

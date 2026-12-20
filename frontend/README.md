# Loomi frontend

React + Vite frontend for Loomi. Pages: Home, Login, Signup, Dashboard.

## Run with Docker Compose

Put this folder next to your backend (for example `./frontend`) and add this service to your existing `docker-compose.yml`:

```yaml
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"
    env_file:
      - ./frontend/.env      # copy .env.example to .env and edit (base URL, proxy target)
    volumes:
      - ./frontend:/app
      - /app/node_modules
    depends_on:
      - backend
```

Then `docker compose up --build` and open http://localhost:5173.

## Run without Docker

```bash
npm install
VITE_PROXY_TARGET=http://localhost:8000 npm run dev
```

## How it talks to the API

The browser calls `/api/...`. The Vite dev server forwards that to the backend and strips `/api`, so there is no CORS setup.

| Action | Request | Body |
| --- | --- | --- |
| Signup | `POST /auth/signup` | `{ name, email, password }` |
| Login | `POST /auth/login` | `{ email, password }` |

- Change the two paths in `src/api/auth.js` if your router uses different ones.
- Both endpoints return `{ user, session: { access_token, refresh_token, expires_at, ... } }` (parsed in `parseSession`, `src/api/auth.js`). If signup returns no session, the user is sent to Login.
- Stored in `localStorage` (key `loomi.session`): access token, refresh token, session id (the `session_id` claim inside the access token), expiry and basic user info. Read them with `useAuth()`.
- Send `Authorization: Bearer <token>` on protected calls: `request(path, { token })` in `src/api/client.js` already does this.
- Errors read FastAPI's `{ "detail": ... }` format, including 422 field errors.
- `/dashboard` is protected.

## Structure

```
src/
  api/         client.js (fetch wrapper), auth.js (endpoints)
  context/     AuthContext.jsx
  components/  Brand, Field, AuthShell, PipelineArt, RouteGuards
  pages/       Home, Login, Signup, Dashboard
  lib/         validate.js, useTitle.js
  styles/      index.css
```
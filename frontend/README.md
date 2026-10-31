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
| Current user | `GET /auth/me` | none (Bearer token required) |
| Edit profile | `PATCH /auth/me` | `{ name?, email? }`, only changed fields (Bearer token required). Returns `{ user }` |
| List projects | `GET /projects` | none. Returns an array |
| Create project | `POST /projects` | `{ projectName, description? }`. Returns `{ success, project_id }` |
| Get project | `GET /projects/{id}` | none |
| Rename project | `PATCH /projects/{id}/name?project_id={id}&name=...` | query params, no body |
| Edit description | `PATCH /projects/{id}/description?project_id={id}&description=...` | query params, no body |
| Delete project | `DELETE /projects/{id}` | none |
| Upload dataset | `POST /projects/{project_id}/datasets` | `multipart/form-data`: `data` (text) + `file` (the CSV) |
| Dataset info | `GET /datasets/{dataset_id}` | none |
| Preview (10 rows) | `GET /datasets/{project_id}/preview` | none. Takes the **project** id |
| All rows | `GET /project/{project_id}/datasets` | none. Takes the **project** id |
| Columns | `GET /datasets/{dataset_id}/columns` | none |
| Set target | `POST /datasets/{dataset_id}/target` | `{ target_column }` |
| Delete dataset | `DELETE /datasets/{dataset_id}` | none |

### Dataset notes

- Every dataset endpoint is limited to **5 requests per minute**. The frontend shares identical GETs for 20 seconds (`src/api/datasets.js`) and shows "Too many requests" on HTTP 429.
- **Guesses to check against the backend** (both are one line in `src/api/datasets.js`):
  - the text sent in the `data` form field is the file name;
  - the target body is `{ "target_column": "<name>" }`.
  If an upload or target call fails, open DevTools, Network, the failed request, Response: a 422 names the field the backend expects.
- A project with no dataset must answer **404** on the preview endpoint; that is how the page knows to show the upload box.
- Only the upload response contains `dataset_id`, so the browser remembers it per project (`localStorage`, key `loomi.datasets`). If `GET /projects/{id}` ever returns `dataset_id` (or `dataset.id`), the page uses that instead.
- Right after an upload the column list can be empty while the background task runs; the page shows "still being analysed" with a Check again button.

All project and dataset endpoints send the Bearer token. Pages: `/dashboard` (project list), `/projects/:projectId` (detail, edit, delete).

- Change the two paths in `src/api/auth.js` if your router uses different ones.
- Both endpoints return `{ user, session: { access_token, refresh_token, expires_at, ... } }` (parsed in `parseSession`, `src/api/auth.js`). If signup returns no session, the user is sent to Login.
- Stored in `localStorage` (key `loomi.session`): access token, refresh token, session id (the `session_id` claim inside the access token), expiry and basic user info. Read them with `useAuth()`.
- Send `Authorization: Bearer <token>` on protected calls: `request(path, { token })` in `src/api/client.js` already does this.
- Errors read FastAPI's `{ "detail": ... }` format, including 422 field errors.
- `/dashboard` is protected.

## Scripts

| Command | What it does |
| --- | --- |
| `npm run dev` | Dev server with hot reload |
| `npm test` | Runs all tests once (Vitest + React Testing Library) |
| `npm run test:watch` | Re-runs tests when files change |
| `npm run lint` | ESLint: catches unused variables, hook mistakes, etc. |
| `npm run build` | Production build into `dist/` |
| `npm run check` | Lint + tests + build, the same as CI. Run it before every push |

In Docker: `docker compose exec frontend npm test`.

## Tests

Tests sit next to the code they cover (`Login.test.jsx` next to `Login.jsx`).

- **API layer** (`src/api/*.test.js`): request headers, error parsing, Supabase session parsing, project URLs and encoding.
- **Pages** (`src/pages/*.test.jsx`, `src/App.test.jsx`): login, signup, route protection, project list, create, edit, delete. The backend is faked with `mockApi()` in `src/test/utils.jsx`, so no server is needed.

To test something new, copy a nearby test: `signIn()` (fake logged-in user), `mockApi(handler)` (fake backend), `renderApp('/route')`.

## CI

`.github/workflows/frontend-ci.yml` runs on every pull request and every push to `main` that touches `frontend/`: install (`npm ci`), lint, test, build, then a Docker image build. `.github/dependabot.yml` opens a weekly PR with dependency updates. The workflow assumes this folder is called `frontend/` at the repo root. If it is its own repo, remove the `working-directory`, `paths` and `directory: /frontend` lines.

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
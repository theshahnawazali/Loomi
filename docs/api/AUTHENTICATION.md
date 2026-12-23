# Authentication API

Authentication is provided by Supabase Auth. For protected routes, Loomi expects the Supabase access token in the `Authorization` header. The API does not define application roles or admin permissions.

Base paths are direct backend paths (for example `http://localhost:8000/auth/me`). The frontend's Vite proxy may add `/api` and strips it before forwarding.

## Shared authentication behavior

The `get_current_user` dependency requires a header beginning exactly with `Bearer ` and passes the remaining token to Supabase `get_user`. Missing headers are rejected by FastAPI with `422`; malformed, invalid, or expired credentials return `401`. A Supabase connection failure may return `503`.

Protected auth routes: refresh, logout, get current user, update current user, and update password. Signup and login are public.

## Sign up

### `POST /auth/signup`

Creates a Supabase Auth account using email/password and stores `name` as user metadata `display_name`. Use this to register a new account. No bearer token is required. Rate limit: 5/minute.

**Headers:** `Content-Type: application/json`.

**JSON body (`SignUp`):**

| Field | Type | Required | Validation |
|---|---|---:|---|
| `name` | string | Yes | Must not be an empty string |
| `email` | email string | Yes | Pydantic `EmailStr` and the handler's email regex |
| `password` | string | Yes | Must not be empty; at least 8 characters |

Whitespace-only name/password are not trimmed before emptiness checks. Pydantic may reject malformed/missing values with `422` before handler logic.

```bash
curl -X POST http://localhost:8000/auth/signup \
  -H 'Content-Type: application/json' \
  -d '{"name":"Sam Rivera","email":"sam@example.com","password":"correct-horse-42"}'
```

**Success:** `200 OK`, the Supabase Auth `sign_up` response is returned directly. Exact response fields depend on Supabase Auth/configuration and are **Not confirmed from implementation**; email confirmation settings may affect whether a session is present.

**Errors:** custom empty-field, email-regex, and short-password errors return `422` as `{"success":false,"message":"..."}`. Pydantic input validation also returns `422` with `detail`. A Supabase `AuthApiError` becomes `400` with `{"detail":"<provider error>"}`. Other provider/runtime errors are not explicitly translated here.

## Login

### `POST /auth/login`

Exchanges credentials for a Supabase Auth sign-in response. No bearer token is required. Rate limit: 5/minute.

**Headers:** `Content-Type: application/json`.

**JSON body (`Login`):**

| Field | Type | Required | Validation |
|---|---|---:|---|
| `email` | email string | Yes | `EmailStr` and handler email regex |
| `password` | string | Yes | Non-empty and at least 8 characters |

```bash
curl -X POST http://localhost:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"sam@example.com","password":"correct-horse-42"}'
```

**Success:** `200 OK`; returns the Supabase `sign_in_with_password` response without reshaping it. Exact fields depend on Supabase and are **Not confirmed from implementation**.

**Errors:** custom validation conditions return `422` as described for signup. Pydantic failures return `422`. A Supabase `AuthApiError` is returned as `400` with provider text in `detail`.

## Refresh session

### `POST /auth/refresh`

Requests a Supabase session refresh using body field `token`. The route also requires a currently valid bearer access token due to `get_current_user`; therefore this implementation does not confirm that an expired access token alone can reach the refresh operation. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

**JSON body (`RefreshToken`):**

| Field | Type | Required |
|---|---|---:|
| `token` | string | Yes |

```bash
curl -X POST http://localhost:8000/auth/refresh \
  -H 'Authorization: Bearer YOUR_CURRENT_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"token":"YOUR_REFRESH_TOKEN"}'
```

**Success:** `200 OK`; returns Supabase `refresh_session` response directly. Its exact shape is **Not confirmed from implementation**.

**Errors:** `401` from the bearer dependency if authentication fails; `422` for request validation; `500` with provider error text in `detail` when Supabase raises `AuthApiError`; `429` on rate limit.

## Logout

### `GET /auth/logout`

Calls Supabase `sign_out` for an authenticated request. Rate limit: 2/minute.

**Headers:** `Authorization: Bearer <access_token>`. No query or body parameters.

```bash
curl http://localhost:8000/auth/logout \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success:** `200 OK`; the Supabase `sign_out` response is returned as-is and exact shape is **Not confirmed from implementation**.

**Errors:** bearer dependency errors (`401`, or `503` if Supabase is unavailable), `500` with provider error text on `AuthApiError`, and `429` on rate limit.

## Get current user

### `GET /auth/me`

Returns the user object produced by Supabase token validation, wrapped in the dependency result. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`.

```bash
curl http://localhost:8000/auth/me \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN'
```

**Success (`200 OK`):** the dependency returns `{"user": <Supabase user>, "access_token": "<provided token>"}` and the handler returns this object directly. Exact user fields are provider-defined.

**Errors:** `401` invalid/missing/expired token (a missing required header may be `422`); `503` if Supabase Auth is temporarily unavailable; `429` on rate limit.

## Update current user

### `PATCH /auth/me`

Updates the authenticated Supabase user's email and/or `display_name`. Rate limit: 5/minute.

**Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

**JSON body (`User`):** `name` and `email` are nullable strings with defaults of `null`; both are optional at the schema level. `email` is a plain string here, not `EmailStr`. The handler sends both values to Supabase (including `null` when omitted) and nests `name` under `user_metadata.display_name`.

```bash
curl -X PATCH http://localhost:8000/auth/me \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"name":"Sam Rivera","email":"sam@example.com"}'
```

**Success (`200 OK`):**

```json
{
  "message": "Details set Successfull",
  "response": "<Supabase admin.update_user_by_id response>"
}
```

The `response` value is the provider's object; exact fields are **Not confirmed from implementation**.

**Errors:** bearer dependency errors; `503` for `httpx.ReadTimeout`; any other exception is caught and mapped to `401` with `"Could not authenticate user"`; `429` on rate limit.

## Update password

### `POST /auth/update-password`

Changes the password for the authenticated Supabase user. This route has no explicit route-specific rate limit.

**Headers:** `Authorization: Bearer <access_token>`, `Content-Type: application/json`.

**JSON body (`ResetPassword`):**

| Field | Type | Required | Additional validation |
|---|---|---:|---|
| `new_password` | string | Yes | No minimum length is enforced by this route's schema/handler |

```bash
curl -X POST http://localhost:8000/auth/update-password \
  -H 'Authorization: Bearer YOUR_ACCESS_TOKEN' \
  -H 'Content-Type: application/json' \
  -d '{"new_password":"a-new-password"}'
```

**Success (`200 OK`):**

```json
{"message":"Password updated successfully"}
```

**Errors:** bearer dependency errors; `422` for missing body field; `401` with `"Password update failed or authentication expired"` on `AuthApiError`. Other exception handling is **Not confirmed from implementation**.

## Typical integration flow

1. Register with `POST /auth/signup`, or authenticate with `POST /auth/login`.
2. Read the access token from the provider response when a session is returned. The exact provider response shape varies with Supabase configuration.
3. Send that token as a Bearer token to protected endpoints.
4. To refresh, send the refresh token in `{"token":"..."}` to `/auth/refresh`; note that the current implementation additionally validates a bearer access token.
5. To end a session or change account details, call logout, profile update, or password update as appropriate.

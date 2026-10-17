# Authentication API Documentation

This page serves as the complete guide for handling User Authentication in our application using **JWT (JSON Web Tokens)**. Users can sign up, log in, and refresh their sessions securely using these endpoints.

## 🚀 Overview

Our authentication system uses a three-step process:
1.  **Signup:** New users register with an email and password.
2.  **Login:** Existing users authenticate to get access tokens.
3.  **Refresh:** When the access token expires, users can log in using a Refresh Token without logging out completely.

### 🛡️ Security Features
*   **Password Policy:** Minimum length of 8 characters required.
*   **Email Validation:** Only valid email formats are accepted (no spaces before/after).
*   **Session Management:** Login attempts create session records to prevent abuse.
*   **Token Types:** We issue both Access Tokens (short-lived) and Refresh Tokens (long-lived).

---

## 📊 Authentication Flow Diagram

A visual representation of how the tokens are generated:

```mermaid
graph TD
    A[User] -->|1. Sign up| B(API: POST /auth/signup)
    B -->|Success| C{Return JWTs}
    C --> D[Access Token]
    C --> E[Refresh Token]
    
    F[User] -->|2. Login| B
    B --> G{Verify Credentials}
    G -->|Valid| H[Return JWTs + Session]
    G -->|Invalid| I[Error Response]
    
    D --> J[API Call]
    J --> K{Token Expired?}
    K -->|Yes| L[Use Refresh Token]
    L --> M(API: POST /auth/refresh)
    M --> N[New Access Token]
    N --> D
```

## 1. Sign Up Endpoint

Registers a new user with their name, email, and password.

| Property | Type | Description |
|---|---|---|
| `method` | POST | - |
| `path` | `/auth/signup` | - |
| `body` | JSON | User Registration Data |

### 🧪 Request Example (JSON)

```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "password": "secure123"
}
```

### ✅ Success Response (HTTP 200 OK)

Returns a JSON object with tokens and user ID.

```json
{
  "success": true,
  "user_id": 1,
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6..."
}
```

### ❌ Error Handling (HTTP 400 Bad Request)

If fields are empty, email format is invalid, or password is less than 8 characters.

| Error Code | Description | Example Message |
|---|---|---|
| `InputFieldCannotBeEmpty` | Name, Email, or Password is missing. | "Email cannot be empty." |
| `InputValidEmail` | Invalid email format (e.g., has spaces). | "Invalid email format." |
| `PasswordLength` | Password must be at least 8 characters. | "Password is too short." |
| `EmailAlreadyExist` | User with this email already exists. | "User with this email already registered." |

---

## 2. Login Endpoint

Authenticates a user based on their email and password. Generates new tokens if login details match.

| Property | Type | Description |
|---|---|---|
| `method` | POST | - |
| `path` | `/auth/login` | - |
| `body` | JSON | Login Data (Email + Password) |

### 🧪 Request Example (JSON)

```json
{
  "email": "john@example.com",
  "password": "secure123"
}
```

### ✅ Success Response (HTTP 200 OK)

Returns user data and tokens. Session details are automatically created in the database to ensure secure login tracking.

```json
{
  "success": true,
  "user_id": 1,
  "access_token": "eyJhbGci...",
  "refresh_token": "eyJhbGci..."
}
```

### ❌ Error Handling (HTTP 403/400)

If email or password is missing, invalid, or user doesn't exist.

- **`EmailDoesNotExist`**: The provided email was not found in the system.
- **General Validation Errors**: See Sign Up errors if input format is incorrect.

---

## 3. Refresh Token Endpoint

When a user's Access Token expires, they can use this endpoint to get a new one using a valid Refresh Token.

| Property | Type | Description |
|---|---|---|
| `method` | POST | - |
| `path` | `/auth/refresh` | - |
| `body` | JSON | Only requires a refresh token |

### 🧪 Request Example (JSON)

```json
{
  "token": "eyJhbGciOiJIUzI1NiIs..."
}
```

> **Note:** The `token` value should contain the old Refresh Token.

### ✅ Success Response (HTTP 200 OK)

Returns only the new access token to replace the expired one.

```json
{
  "success": true,
  "access_token": "eyJhbGciOiJIUzI1NiIs..."
}
```

> **Note:** The returned `access_token` is the new Access Token.

### ❌ Error Handling (HTTP 401 Unauthorized)

| Error | Description |
|---|---|
| `Refresh token can not be empty` | Body is missing or invalid. |
| `Invalid refresh token` | The token provided is expired or does not match any session record. |

---

## 📝 Usage Notes & Best Practices

1. **Security:** Store tokens securely (e.g., HttpOnly cookies or secure client-side storage). Never share `refresh_token` via email or social media links.

2. **Password Policy:** Users should use strong, unique passwords. The minimum password length enforced is 8 characters.

3. **Email Validation:** The system enforces strict email regex (`[^@\s]+@[^@\s]+\.[^@\s]+`) to ensure no spaces are present near the `@` symbol.

4. **Rate Limiting:** (Recommended) Implement rate limiting on `/auth/refresh` to prevent token flooding attacks.

---

## 📌 API Summary

| Endpoint | Method | Description |
|---|---|---|
| `/auth/signup` | POST | Register a new user |
| `/auth/login` | POST | Authenticate user and generate tokens |
| `/auth/refresh` | POST | Generate a new access token |

---

**Last Updated:** September 21, 2026

**Version:** 1.0.0
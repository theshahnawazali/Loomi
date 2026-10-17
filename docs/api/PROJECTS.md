# Projects API Documentation

This section provides a complete guide for managing project-related operations in our application. Users can **create**, **list**, **view**, and **update** their own projects securely via RESTful endpoints. All project actions are protected by authentication to ensure only authorized users can access them.

---

## 🚀 Overview

The Projects API manages CRUD (Create, Read, Update) operations for user-created projects. The system enforces strict ownership verification—users can only view, update, or delete their own projects. This prevents data from being accidentally viewed or tampered with by unauthorized users.

### 🔐 Security Features
*   **Authentication Required:** All endpoints require a valid JWT token to verify the current user.
*   **Ownership Enforcement:** Only operations are allowed on projects belonging to the logged-in user.
*   **Input Validation:** Project names and descriptions are validated to prevent empty or invalid data.

---

## 1. Create Project (Create)

Allows users to create a new project with a name and optional description.

| **Property** | **Type** | **Description** |
| :--- | :--- | :--- |
| `method` | POST | - |
| `path` | `/projects` | - |
| `body` | JSON | Project Details Data |
| `headers` | Content-Type: application/json | Required for JSON body |

### 🧪 Request Example (JSON)

```json
{
  "projectName": "My Website",
  "description": "Building a new personal portfolio site."
}

```

> ***Note:*** ***`projectName`*** ***is required, but*** ***`description`*** ***is optional.***

### ✅ Success Response (HTTP 201 Created)

Returns a simple project object with the newly generated ID.

```
{
  "success": true,
  "project_id": 1
}

```

### ❌ Error Handling (HTTP Status Codes)

| **ErrorDescriptionResponse Message** |                                       |                                         |
| ------------------------------------ | ------------------------------------- | --------------------------------------- |
| `400 - Project name required`        | Missing project name or empty string. | "Project name required."                |
| `409 - Project already exists`       | Duplicate project names (same user).  | "Project with this name already exist." |

---

## 2. Get All Projects

Retrieves a list of all projects owned by the authenticated user. Useful for showing the user their dashboard or available tasks.

| **PropertyTypeDescription** |                                |                    |
| --------------------------- | ------------------------------ | ------------------ |
| `method`                    | GET                            | -                  |
| `path`                      | `/projects`                    | -                  |
| `headers`                   | Authorization: Bearer \<token> | JWT Token Required |

### ✅ Success Response (HTTP 200 OK)

Returns a list of project objects. If no projects exist, the API returns a friendly error message instead of an empty array.

```
{
  "projects": [
    {
      "id": 1,
      "project_name": "Portfolio Site",
      "description": "Building personal brand.",
      "created_at": "2024-05-01T10:30:00Z"
    }
  ]
}

```

### ❌ Error Handling (HTTP Status Codes)

| **ErrorDescriptionResponse Message** |                        |                                            |
| ------------------------------------ | ---------------------- | ------------------------------------------ |
| `200 - Empty List`                   | No projects available. | "No projects are available at the moment." |

---

## 3. Get Specific Project (Read)

Retrieves details of a specific project based on its unique ID.

| **PropertyTypeDescription** |                          |                                  |
| --------------------------- | ------------------------ | -------------------------------- |
| `method`                    | GET                      | -                                |
| `path`                      | `/projects/{project_id}` | Project must belong to the user. |

### 📂 Response Example (HTTP 200 OK)

Returns a full project object with metadata.

```
{
  "id": 1,
  "project_name": "Portfolio Site",
  "description": "Building personal brand.",
  "created_at": "2024-05-01T10:30:00Z",
  "updated_at": "2024-05-05T12:00:00Z"
}

```

### ❌ Error Handling (HTTP Status Codes)

| **ErrorDescriptionResponse Message** |                                 |                                              |
| ------------------------------------ | ------------------------------- | -------------------------------------------- |
| `404 - Project not found`            | Project does not exist.         | "No project available."                      |
| `401/Forbidden`                      | User does not own this project. | Access denied (enforced by ownership check). |

---

## 4. Update Project Name (Patch)

Updates the name of a specific project. Only the project's owner can perform this action.

| **PropertyTypeDescription** |                                |                        |
| --------------------------- | ------------------------------ | ---------------------- |
| `method`                    | PATCH                          | -                      |
| `path`                      | `/projects/{id}/name`          | -                      |
| `body`                      | JSON                           | Project Name           |
| `headers`                   | Content-Type: application/json | Required for JSON body |

### 🧪 Request Example (JSON)

```
{
  "name": "Portfolio Site - New Design"
}

```

### ✅ Success Response (HTTP 200 OK)

Confirms the update and returns a success message.

```
{
  "message": "Name change successfull"
}

```

### ❌ Error Handling (HTTP Status Codes)

| **ErrorDescriptionResponse Message** |                                |                                              |
| ------------------------------------ | ------------------------------ | -------------------------------------------- |
| `404 - Project not found`            | ID does not exist.             | "No project available."                      |
| `403/Forbidden`                      | User doesn't own this project. | Access denied (enforced by ownership check). |

---

## 5. Update Project Description (Patch)

Updates the description of a specific project without modifying the name.

| **PropertyTypeDescription** |                                |                        |
| --------------------------- | ------------------------------ | ---------------------- |
| `method`                    | PATCH                          | -                      |
| `path`                      | `/projects/{id}/description`   | -                      |
| `body`                      | JSON                           | Project Description    |
| `headers`                   | Content-Type: application/json | Required for JSON body |

### 🧪 Request Example (JSON)

```
{
  "description": "This project has been updated."
}

```

### ✅ Success Response (HTTP 200 OK)

Confirms the update. Note that timestamp is automatically updated on the server.

```
{
  "message": "Description change successfull"
}

```

---

## 6. Delete Project (Delete)

Removes a project from the system permanently. Only the project's owner can delete their own project.

| **PropertyTypeDescription** |                          |                         |
| --------------------------- | ------------------------ | ----------------------- |
| `method`                    | DELETE                   | -                       |
| `path`                      | `/projects/{project_id}` | Project ID is required. |

### ✅ Success Response (HTTP 200 OK)

Confirms the deletion and returns a success message.

```
{
  "message": "Project delete successfull."
}

```

### ❌ Error Handling (HTTP Status Codes)

| **ErrorDescriptionResponse Message** |                                |                                              |
| ------------------------------------ | ------------------------------ | -------------------------------------------- |
| `404 - Project not found`            | ID does not exist.             | "Project Not found"                          |
| `403/Forbidden`                      | User doesn't own this project. | Access denied (enforced by ownership check). |

---

## 🔧 Request Schema Definition

The following Pydantic models define the expected structure for each request body:

### `ProjectDetails` Model

```
class ProjectDetails(BaseModel):
    projectName: str
    description: Optional[str] = None

```

---

## 🛡️ Best Practices & Notes

1. **Ownership Control**: Do not attempt to access, edit, or delete a project without proper authentication and ownership verification.
2. **Use Refresh Tokens**: Since these endpoints require user sessions, always ensure the `refresh_token` is stored securely for long-term token management.
3. **Timestamps**: Every project update automatically records an `updated_at` timestamp in UTC. This is useful for auditing or change tracking.
4. **Empty Strings**: The API considers empty strings (after `.strip()`) as invalid for the `projectName`.

---

*Last Updated: [Insert Date]* *Version: 1.0.0*

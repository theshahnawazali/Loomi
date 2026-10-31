import { request } from './client'

// All endpoints need the Bearer token.

export const listProjects = (token) => request('/projects', { token })

export const getProject = (token, id) => request(`/projects/${encodeURIComponent(id)}`, { token })

// Only the name is required. Returns { success, project_id }.
export const createProject = (token, { name, description }) =>
  request('/projects', {
    method: 'POST',
    token,
    body: { projectName: name, ...(description ? { description } : {}) },
  })

// The backend reads these two values from the query string, not from a body.
export const renameProject = (token, id, name) =>
  request(`/projects/${id}/name?project_id=${id}&name=${encodeURIComponent(name)}`, {
    method: 'PATCH',
    token,
  })

export const setProjectDescription = (token, id, description) =>
  request(`/projects/${id}/description?project_id=${id}&description=${encodeURIComponent(description)}`, {
    method: 'PATCH',
    token,
  })

export const deleteProject = (token, id) =>
  request(`/projects/${encodeURIComponent(id)}`, { method: 'DELETE', token })

// API shape (snake_case) -> the shape the UI uses.
export const parseProject = (p = {}) => ({
  id: p.id,
  name: p.project_name ?? '',
  description: p.description ?? '',
  createdAt: p.created_at ?? null,
  updatedAt: p.updated_at ?? null,
  // Not returned yet. If the backend adds it to GET /projects/{id}, the page uses it automatically.
  datasetId: p.dataset_id ?? p.dataset?.id ?? null,
})
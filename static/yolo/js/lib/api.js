const csrfToken = document.querySelector('meta[name="csrf-token"]').content;

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

async function request(url, options = {}) {
  const response = await fetch(url, options);
  const data = await response.json().catch(() => null);

  if (!response.ok || !data) {
    throw new ApiError(data?.error ?? "Something went wrong. Reload the page.", response.status);
  }
  return data;
}

const write = (method) => (url, body) =>
  request(url, { method, body, headers: { "X-CSRFToken": csrfToken } });

export const post = write("POST");
export const remove = write("DELETE");

export function get(url, params = {}, signal) {
  const query = new URLSearchParams(Object.entries(params).filter(([, value]) => value !== ""));
  return request(`${url}?${query}`, { signal });
}

export const errorMessage = (error) =>
  error instanceof ApiError ? error.message : "The server did not respond.";

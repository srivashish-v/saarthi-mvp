const baseUrl = (import.meta.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '');
const tokenKey = 'saarthi.access_token';
export const authStore = { get: () => localStorage.getItem(tokenKey), set: (token: string) => localStorage.setItem(tokenKey, token), clear: () => localStorage.removeItem(tokenKey) };
export class ApiError extends Error { constructor(public status: number, message: string) { super(message); } }
export async function request<T>(path: string, init: RequestInit = {}): Promise<T> {
  const token = authStore.get();
  const headers = new Headers(init.headers);
  if (!(init.body instanceof FormData)) headers.set('Content-Type', 'application/json');
  if (token) headers.set('Authorization', `Bearer ${token}`);
  let response: Response;
  try { response = await fetch(`${baseUrl}${path}`, { ...init, headers }); }
  catch { throw new ApiError(0, 'Unable to reach SAARTHI. Please check your connection and try again.'); }
  if (response.status === 401) { authStore.clear(); window.dispatchEvent(new Event('saarthi:unauthorized')); throw new ApiError(401, 'Your session has ended. Please log in again.'); }
  if (!response.ok) { const body = await response.json().catch(() => null); const detail = body?.detail; throw new ApiError(response.status, Array.isArray(detail) ? 'Please check the highlighted information.' : detail || `Request failed (${response.status}).`); }
  return response.status === 204 ? (undefined as T) : response.json();
}

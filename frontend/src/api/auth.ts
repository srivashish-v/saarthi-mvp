import { request } from './client';
export type Credentials = { email: string; password: string };
export type LoginResponse = { access_token: string; token_type?: string };
export const register = (data: Credentials) => request<unknown>('/auth/register', { method: 'POST', body: JSON.stringify(data) });
export const login = (data: Credentials) => request<LoginResponse>('/auth/login', { method: 'POST', body: JSON.stringify(data) });

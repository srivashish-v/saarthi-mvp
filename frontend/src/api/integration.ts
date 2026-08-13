/** Kept for compatibility with existing imports. New code should use feature APIs. */
import { request } from './client';
export const contractEndpoint = <T>(path: string, init?: RequestInit) => request<T>(path, init);

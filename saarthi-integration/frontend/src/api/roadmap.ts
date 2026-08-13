import { request } from './client';

export const roadmapApi = {
  generate: () => request<Record<string, unknown>>('/roadmap/generate', { method: 'POST' }),
};

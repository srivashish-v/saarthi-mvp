import { request } from './client';

export type DashboardResponse = {
  profile: Record<string, unknown>;
  resume: Record<string, unknown>;
  coding_assessment: Record<string, unknown>;
  interview: Record<string, unknown>;
  skelly: Record<string, unknown>;
  roadmap: Record<string, unknown>;
  next_action: Record<string, unknown>;
  chat: Record<string, unknown>;
};

export const dashboardApi = {
  get: () => request<DashboardResponse>('/dashboard'),
};

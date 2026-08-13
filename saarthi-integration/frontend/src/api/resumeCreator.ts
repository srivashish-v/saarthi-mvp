import { request } from './client';

export type ResumeCreatorResponse = {
  session_id: string;
  status: string;
  assistant_message?: string | null;
  structured_data: Record<string, unknown>;
  missing_information: unknown[];
  readiness_score?: number | null;
  readiness_analysis?: Record<string, unknown> | null;
  next_action: string;
  resume_id?: string | null;
  messages?: Array<Record<string, unknown>>;
};

export const resumeCreatorApi = {
  start: (target_role?: string) =>
    request<ResumeCreatorResponse>('/resume-creator/start', {
      method: 'POST',
      body: JSON.stringify({ target_role: target_role || null }),
    }),
  get: (sessionId: string) =>
    request<ResumeCreatorResponse>(`/resume-creator/${sessionId}`),
  message: (sessionId: string, message: string) =>
    request<ResumeCreatorResponse>(`/resume-creator/${sessionId}/message`, {
      method: 'POST',
      body: JSON.stringify({ message }),
    }),
  analyze: (sessionId: string) =>
    request<ResumeCreatorResponse>(`/resume-creator/${sessionId}/analyze`, {
      method: 'POST',
    }),
  finalize: (sessionId: string, title?: string, template_name = 'classic') =>
    request<ResumeCreatorResponse>(`/resume-creator/${sessionId}/finalize`, {
      method: 'POST',
      body: JSON.stringify({ title: title || null, template_name }),
    }),
};

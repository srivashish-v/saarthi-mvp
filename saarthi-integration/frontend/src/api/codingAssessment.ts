import { request } from './client';

export type CodingAssessment = {
  assessment_id: string;
  status: string;
  language: string;
  problem_title: string;
  problem_statement: string;
  difficulty?: string | null;
  input_format?: string | null;
  output_format?: string | null;
  constraints?: unknown[];
  examples?: unknown[];
};

export type CodingResult = {
  assessment_id: string;
  status: string;
  score: number | null;
  evaluation: Record<string, unknown> | null;
};

export const codingAssessmentApi = {
  start: (language = 'python') =>
    request<CodingAssessment>('/coding/start', {
      method: 'POST',
      body: JSON.stringify({ language }),
    }),
  submit: (assessmentId: string, code: string) =>
    request<Record<string, unknown>>(`/coding/${assessmentId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ code }),
    }),
  get: (assessmentId: string) =>
    request<Record<string, unknown>>(`/coding/${assessmentId}`),
  result: (assessmentId: string) =>
    request<CodingResult>(`/coding/${assessmentId}/result`),
};

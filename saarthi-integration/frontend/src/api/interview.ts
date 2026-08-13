import { request } from './client';

export type InterviewStartResponse = {
  message: string;
  interview_id: string;
  role: string;
  interview_type: string;
  total_questions: number;
  status: string;
  first_question: {
    question_number: number;
    question: string;
    question_type?: string | null;
  };
};

export const interviewApi = {
  start: () => request<InterviewStartResponse>('/interview/start', { method: 'POST' }),
  answer: (interviewId: string, answer: string) =>
    request<Record<string, unknown>>(`/interview/${interviewId}/answer`, {
      method: 'POST',
      body: JSON.stringify({ answer }),
    }),
  report: (interviewId: string) =>
    request<Record<string, unknown>>(`/interview/${interviewId}/report`),
};

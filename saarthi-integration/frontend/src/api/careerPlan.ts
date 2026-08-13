import { request } from './client';

export type CareerPlanInput = {
  goal: string;
  target_date: string;
  priority_areas: string[];
  additional_context?: string | null;
};

export const careerPlanApi = {
  save: (data: CareerPlanInput) =>
    request<Record<string, unknown>>('/career-plan/', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
};

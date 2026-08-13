import { request } from './client';

export const careerProfileApi = {
  selectRole: (target_role: string) =>
    request<Record<string, unknown>>('/career-profile/role', {
      method: 'POST',
      body: JSON.stringify({ target_role }),
    }),
};

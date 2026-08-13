import { request } from './client';

export type ResumeUploadResponse = {
  message: string;
  resume_id: string;
  file_name: string;
  career_profile_id: string;
  user_id: string;
  cached?: boolean;
  analysis?: Record<string, unknown> | null;
};

export const resumeApi = {
  upload: (file: File) => {
    const form = new FormData();
    form.append('file', file);
    return request<ResumeUploadResponse>('/resume/upload', {
      method: 'POST',
      body: form,
    });
  },
};

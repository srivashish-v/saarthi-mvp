import { request } from './client';

export type ChatMessage = {
  message: string;
  context?: string | null;
};

export const chatbotApi = {
  send: (data: ChatMessage) =>
    request<Record<string, unknown>>('/chat/message', {
      method: 'POST',
      body: JSON.stringify(data),
    }),
  history: (limit = 50) =>
    request<Record<string, unknown>>(`/chat/history?limit=${limit}`),
  clearHistory: () =>
    request<Record<string, unknown>>('/chat/history', { method: 'DELETE' }),
};

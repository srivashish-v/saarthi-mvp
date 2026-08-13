import { request } from './client';
export type Dashboard = { profile:any; resume:any; coding_assessment:any; interview:any; skelly:any; roadmap:any; next_action:any; chat:any };
export const getDashboard = () => request<Dashboard>('/dashboard');

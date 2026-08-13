import { request } from './client';
export const generateRoadmap=()=>request<any>('/roadmap/generate',{method:'POST'});

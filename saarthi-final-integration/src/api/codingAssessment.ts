import { request } from './client';
export const startCoding=(language='python')=>request<any>('/coding/start',{method:'POST',body:JSON.stringify({language})});
export const submitCoding=(id:string,code:string)=>request<any>(`/coding/${id}/submit`,{method:'POST',body:JSON.stringify({code})});
export const getCoding=(id:string)=>request<any>(`/coding/${id}`);
export const getCodingResult=(id:string)=>request<any>(`/coding/${id}/result`);

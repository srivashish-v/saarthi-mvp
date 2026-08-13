import { request } from './client';
export const startInterview=()=>request<any>('/interview/start',{method:'POST'});
export const answerInterview=(id:string,answer:string)=>request<any>(`/interview/${id}/answer`,{method:'POST',body:JSON.stringify({answer})});
export const getInterviewReport=(id:string)=>request<any>(`/interview/${id}/report`);

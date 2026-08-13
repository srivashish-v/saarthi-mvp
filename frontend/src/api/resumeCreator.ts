import { request } from './client';
export const startResumeCreator=(target_role?:string)=>request<any>('/resume-creator/start',{method:'POST',body:JSON.stringify({target_role:target_role||null})});
export const getResumeCreator=(id:string)=>request<any>(`/resume-creator/${id}`);
export const sendResumeCreatorMessage=(id:string,message:string)=>request<any>(`/resume-creator/${id}/message`,{method:'POST',body:JSON.stringify({message})});
export const analyzeResumeCreator=(id:string)=>request<any>(`/resume-creator/${id}/analyze`,{method:'POST'});
export const finalizeResumeCreator=(id:string,title?:string)=>request<any>(`/resume-creator/${id}/finalize`,{method:'POST',body:JSON.stringify({title:title||null,template_name:'classic'})});

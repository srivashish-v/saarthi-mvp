import { request } from './client';
export const saveCareerPlan=(data:{goal:string;target_date:string;priority_areas:string[];additional_context?:string})=>request<any>('/career-plan/',{method:'POST',body:JSON.stringify(data)});

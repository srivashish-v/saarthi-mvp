import { request } from './client';
export const selectRole = (target_role:string) => request<any>('/career-profile/role',{method:'POST',body:JSON.stringify({target_role})});

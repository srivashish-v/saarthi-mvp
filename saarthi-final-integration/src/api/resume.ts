import { request } from './client';
export async function uploadResume(file:File){const form=new FormData();form.append('file',file);return request<any>('/resume/upload',{method:'POST',body:form});}

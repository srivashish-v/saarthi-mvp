import { request } from './client';
export const sendChat=(message:string,context='general')=>request<any>('/chat/message',{method:'POST',body:JSON.stringify({message,context})});
export const getChatHistory=()=>request<any>('/chat/history');

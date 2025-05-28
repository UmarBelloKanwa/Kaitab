import { api } from '@lib/api'; // your axios instance

export const login = async (credentials: { contact: string; password: string }) => {
    const res = await api.post('/auth/login', credentials);
    return res.data;
};

export const signup = async (data: { contact: string; password: string }) => {
    const res = await api.post('/auth/signup', data);
    return res.data;
};

export const resend_sgnup_otp = async (data: { contact: string, public_id: string, }) => {
    const res = await api.post('/auth/signup/send-otp', data);
    return res.data;
};
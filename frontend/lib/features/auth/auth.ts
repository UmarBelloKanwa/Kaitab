import { api } from '@lib/api'; // your axios instance
import { FLOW_TYPE } from '@app/constants/authFlow';

export const login = async (credentials: { contact: string; password: string }) => {
    const res = await api.post('/auth/login', credentials);
    return res.data;
}; // Contact and Password

login.contact = async (contact: string) => {
    const res = await api.post('/auth/auth-flow', {contact,  });
    return res.data;
} // Contact only: Because it is just a contact, and the

export const signup = async (data: { contact: string; password: string }) => {
    const res = await api.post('/auth/signup', data);
    return res.data;
};

export const resendSignupOtp = async (data: { contact: string }) => {
    const res = await api.post('/auth/signup/send-otp', data);
    return res.data;
};
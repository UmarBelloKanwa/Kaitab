import { appi as api } from '@lib/api'; // your axios instance

export const submitUserContact = async (contact: {
    contact: string,
    contact_type: string
}) => await api.post('auth/signup/contact', contact);

export const signup = async (data: {
    password: string
}) => await api.post('auth/signup', data);

export const resendSignupOtp = async () =>
    await api.post('auth/signup/send-otp');

export const verifyOtp = async (data: {
    otp_code: string
}) => await api.post('auth/signup/verify-otp', data);


export const login = async (credentials: {
    password: string
}) => await api.post('auth/login', credentials);

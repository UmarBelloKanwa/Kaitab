import { api as API } from '@lib/api'; // your axios instance
import { UserRole } from "@constants/auth-flow";

const api = {
    post: async (endpoint: string, data?: {}) => {
        interface FieldError {
            field: string;
            message: string;
        }
        interface ApiError {
            error: {
                code: number;
                message: string;
                errors: FieldError[];
            };
        }
        try {
            const res = await API.post(`/auth/${endpoint}`, data && data);
            return res.data;
        } catch (error: any) {
            if (error?.response) {
                const errData = (error?.response?.data as ApiError)?.error;
                const fieldErrors = errData?.errors || [];
                const formattedErrors: Record<string, string> = fieldErrors.reduce((acc, err) => {
                    acc[err.field] = err.message;
                    return acc;
                }, {} as Record<string, string>);

                let generalMessage = formattedErrors?.body || errData?.message || "Something went wrong. Please try again.";
                if (fieldErrors.length > 0) { generalMessage = ''; };

                throw { general: generalMessage, ...formattedErrors };
            } else if (error.request) {
                throw { general: "An unexpected error occured, please try again letter" };
            } else {
                throw { general: error.message };
            }
        }
    },
}

export const submitUserContact = async (contact: {
    contact: string,
    contact_type: string
}) => await api.post('signup/contact', contact);

export const signup = async (data: {
    password: string
}) => await api.post('signup', data);

export const resendSignupOtp = async () =>
    await api.post('signup/send-otp');

export const verifyOtp = async (data: {
    otp_code: string
}) => await api.post('signup/verify-otp', data);

export const submitUserInfo = async (data: {
    fullName: string,
    birthDate: string,
    role: UserRole
}) => await api.post('signup/user-info', {
    full_name: data.fullName,
    birth_date: data.birthDate,
    role: data.role
});

export const login = async (credentials: {
    password: string
}) => await api.post('login', credentials);

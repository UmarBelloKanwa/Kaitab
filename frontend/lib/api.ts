import axios from 'axios';

export const api = axios.create({
    baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:8000/api/py/', // base URL of your backend
    withCredentials: true, // send cookies if needed
    headers: {
        'Content-Type': 'application/json',
    },
});

api.interceptors.response.use(
    response => response,
    error => {
        // handle or log errors globally
        return Promise.reject(error);
    }
);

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

const sendRequest = async (endpoint: string, data?: {}, key?: "post" | "get") => {
    try {
        const res = key === "post" ? api.post(`/${endpoint}`, data) : api.get(`/${endpoint}`);
        return (await res).data;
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
            throw { general: "An unexpected error occurred, please try again later" };
        } else {
            throw { general: error.message };
        }
    }
}

export const appi = {
    post: async (endpoint: string, data?: {}) => sendRequest(endpoint, data, 'post'),
    get: async (endpoint: string) => sendRequest(endpoint, undefined, 'get')
}

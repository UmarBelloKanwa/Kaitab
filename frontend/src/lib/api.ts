// api.ts
import axios from 'axios';
import { getApiErrorMessagesClient } from "@messages/apiError";
import { COOKIE_NAME } from '@/i18n/config';


function t() {
    const match = document.cookie.match(new RegExp('(^|; )' + COOKIE_NAME + '=([^;]*)'));
    const locale = match ? decodeURIComponent(match[2]) : "en";
    return getApiErrorMessagesClient(locale);
}

interface FieldError {
    field: string;
    message: string;
}

interface ApiError {
    error: {
        code: number;
        message: string;
        errors?: FieldError[];
    };
}

export const api = axios.create({
    baseURL: process.env.NEXT_PUBLIC_API_BASE_URL,
    withCredentials: true,
    headers: {
        'Content-Type': 'application/json',
    },
});

// Response interceptor
api.interceptors.response.use(
    (response) => response.data,
    async (error) => {

        const originalRequest = error.config;
        const isAuthEndpoint = originalRequest.url?.includes('/auth/');
        const is401 = error.response?.status === 401;

        if (is401 && !isAuthEndpoint && !originalRequest._retry) {
            originalRequest._retry = true;

            try {
                // Call refresh endpoint
                await api.post('/auth/refresh');
                // Retry original request
                return api(originalRequest);
            } catch (refreshError) {
                console.error("Refresh failed:", refreshError);
                // Optionally redirect to login
                window.location.href = '/log-in';
                return Promise.reject(refreshError);
            }
        }

        const trans = t()['apiError'];
        if (error?.response) {
            const errData = (error?.response?.data as ApiError)?.error;
            const fieldErrors = errData?.errors || [];
            const formattedErrors: Record<string, string> = fieldErrors.reduce((acc, err) => {
                acc[err.field] = err.message;
                return acc;
            }, {} as Record<string, string>);

            let generalMessage = formattedErrors?.body || errData?.message || trans.somethingWrong;
            if (fieldErrors.length > 0) {
                generalMessage = '';
            }

            return Promise.reject({ general: generalMessage, ...formattedErrors });
        } else if (error.request) {
            return Promise.reject({ general: trans.anUnexpected });
        } else {
            return Promise.reject({ general: error.message });
        }
    }
);

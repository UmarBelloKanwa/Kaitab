// src/lib/api.ts
import axios, { AxiosInstance } from 'axios';
import { getApiErrorMessagesClient } from "@messages/apiError";
import { COOKIE_NAME } from '@/i18n/config';
import { readLangCookie } from "@/lib/utils/readCookies";

const isServer = typeof window === 'undefined';

export async function createApi(cookieHeader?: string): Promise<AxiosInstance> {
    const headers: Record<string, string> = {
        'Content-Type': 'application/json',
    };

    // On server: include all cookies as string
    if (isServer && cookieHeader) {
        headers['Cookie'] = cookieHeader;
    }

    const instance = axios.create({
        baseURL: isServer
            ? process.env.NEXT_PUBLIC_API_BASE_URL || 'http://127.0.0.1:8000/api/py/'
            : '/api/py/',
        withCredentials: true,
        headers,
    });

    // Response interceptor
    instance.interceptors.response.use(
        (response) => response.data || response,
        async (error) => {
            const originalRequest = error.config;
            const isAuthEndpoint = originalRequest.url?.includes('/auth/');
            const is401 = error.response?.status === 401;

            if (is401 && !isAuthEndpoint && !originalRequest._retry) {
                originalRequest._retry = true;

                try {
                    await instance.post('/auth/refresh');
                    return instance(originalRequest);
                } catch (refreshError) {
                    if (!isServer) {
                        window.location.href = '/log-in';
                    }
                    return Promise.reject(refreshError);
                }
            }

            const locale = isServer
                ? await readLangCookie()
                : (() => {
                    const match = document?.cookie?.match?.(
                        new RegExp('(^|; )' + COOKIE_NAME + '=([^;]*)')
                    );
                    return match ? decodeURIComponent(match[2]) : 'en';
                })();

            const trans = getApiErrorMessagesClient(locale).apiError;
            type ErrorMap = Record<string, string>;
            interface FieldError {
                field: string;
                message: string;
            }
            if (error?.response) {
                const errData = error.response.data?.error || {};
                const fieldErrors = (errData.errors || []) as FieldError[];
                const formattedErrors: ErrorMap = fieldErrors.reduce<ErrorMap>((acc, err) => {
                    acc[err.field] = err.message;
                    return acc;
                }, {} as ErrorMap);

                let generalMessage =
                    formattedErrors.body || errData.message || trans.somethingWrong;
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

    return instance;
}

const apiInstance: Promise<AxiosInstance> = createApi().then(instance => instance).catch(err => {
    console.error('Failed to create API instance:', err);
    throw err;
}) as Promise<AxiosInstance>;

export const api = await apiInstance;
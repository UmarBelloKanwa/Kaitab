import axios from 'axios';

export const api = axios.create({
    baseURL: process.env.NEXT_PUBLIC_API_BASE_URL || 'http://localhost:3000/api/py/', // base URL of your backend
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

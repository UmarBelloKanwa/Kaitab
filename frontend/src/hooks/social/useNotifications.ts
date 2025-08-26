import useSWR from "swr";
import { api } from "@/lib/api";
import React, { useEffect } from "react";
import { Notification } from "@/types/social";

const fetcher = async (url: string) => {
    try {
        const data = await api.get(url);
        return data;
    } catch (err) {
        console.log("Error fetching notifications:", err);
        throw err; // let SWR handle the error state
    }
};

export default function useNotifications() {
    const apiUrl: string = 'notification';
    // @ts-ignore
    const { data, mutate, error, isLoading } = useSWR<Notification[]>(`/${apiUrl}/user-notifications`, fetcher, {
        refreshInterval: 0, // no polling
        revalidateOnFocus: false, // avoid unnecessary fetches on tab change
    });

    const [errors, setErrors] = React.useState(error);

    // SSE for real-time updates
    useEffect(() => {
        const url = "api/py/notification/stream";
        const eventSource = new EventSource(url, { withCredentials: true });

        eventSource.onmessage = (event) => {
            try {
                const newNotification: Notification = JSON.parse(event.data);
                mutate((current) => current ? [newNotification, ...current] : [newNotification], false);
            } catch (err) {
                setErrors(JSON.stringify(err));
                console.log("Error parsing SSE data:", err);
            }
        };

        eventSource.onerror = (err) => {
            setErrors(JSON.stringify(err));
            console.log("SSE connection error:", err);
            eventSource.close(); // optional: auto-close on error
        };

        return () => {
            eventSource.close();
        };
    }, [mutate]);


    // Mark single notification as read
    const markAsRead = async (id: number) => {
        if (!id) return;
        try {
            await api.post(`/${apiUrl}/read/${id}`);
            mutate();
        } catch (err) {
            setErrors(JSON.stringify(err));
            console.log(`Error marking notification ${id} as read:`, err);
        }
    };

    // Mark all notifications as read
    const markAllAsRead = async () => {
        try {
            await api.post(`/${apiUrl}/read-all`);
            mutate();
        } catch (err) {
            setErrors(JSON.stringify(err));
            console.log("Error marking all notifications as read:", err);
        }
    };

    return {
        notifications: data || [],
        unreadCount: (data || []).filter(n => !n.read).length,
        markAsRead,
        markAllAsRead,
        errors,
        isLoading
    };
}

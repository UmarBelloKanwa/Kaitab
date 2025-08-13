import useSWR from "swr";
import axios from "axios";
import { useEffect } from "react";
import { Notification } from "@/types/social";

const fetcher = async (url: string) => {
    try {
        const res = await axios.get(url);
        return res.data;
    } catch (err) {
        console.error("Error fetching notifications:", err);
        throw err; // let SWR handle the error state
    }
};

export function useNotifications() {
    const { data, mutate, error, isLoading } = useSWR<Notification[]>("/api/notifications", fetcher, {
        refreshInterval: 0, // no polling
        revalidateOnFocus: false, // avoid unnecessary fetches on tab change
    });

    // WebSocket for real-time updates
    useEffect(() => {
        const ws = new WebSocket("wss://your-server.com/notifications");

        ws.onmessage = (event) => {
            try {
                const newNotification: Notification = JSON.parse(event.data);
                mutate((current) => current ? [newNotification, ...current] : [newNotification], false);
            } catch (err) {
                console.error("Error parsing WebSocket data:", err);
            }
        };

        ws.onerror = (err) => {
            console.error("WebSocket error:", err);
        };

        return () => {
            ws.close();
        };
    }, [mutate]);

    // Mark single notification as read
    const markAsRead = async (id: number) => {
        try {
            await axios.post(`/api/notifications/${id}/read`);
            mutate();
        } catch (err) {
            console.error(`Error marking notification ${id} as read:`, err);
        }
    };

    // Mark all notifications as read
    const markAllAsRead = async () => {
        try {
            await axios.post(`/api/notifications/read-all`);
            mutate();
        } catch (err) {
            console.error("Error marking all notifications as read:", err);
        }
    };

    return {
        notifications: data || [],
        unreadCount: (data || []).filter(n => !n.read).length,
        markAsRead,
        markAllAsRead,
        error,
        isLoading
    };
}

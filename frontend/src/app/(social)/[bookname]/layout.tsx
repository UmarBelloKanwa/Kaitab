import * as React from "react";
import { notFound } from 'next/navigation';
import { createApi } from "@/lib/api";
import { BookProvider } from "@/context/social/BookPageContext";
import { BookResponse } from "@/types/social";
import { toCamel } from "@/lib/utils";
import getAllCookies from "@/lib/utils/readCookies";

type Props = {
    params: {
        bookname: string;
    };
    children: React.ReactNode;
};

export default async function BookLayout({ params, children }: Props) {
    const resolvedParams = await params;
    const bookname = resolvedParams?.bookname;

    try {
        const cookieHeader = await getAllCookies();
        const api = await createApi(cookieHeader);
        const res = await api.get(`book/${bookname}`);
        const book: BookResponse = toCamel(res) as BookResponse;

        return (
            <BookProvider book={book}>
                {children}
            </BookProvider>
        );
    } catch (error) {
        return notFound();
    }
}
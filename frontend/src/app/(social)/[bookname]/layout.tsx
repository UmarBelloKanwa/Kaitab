import * as React from "react";
import { notFound } from 'next/navigation';
import { api } from "@/lib/api";
import { BookProvider } from "@/context/social/BookPageContext";
import { BookResponse } from "@/types/social";
import { toCamel } from "@/lib/utils";

type Props = {
    params: {
        bookname: string;
    };
    children: React.ReactNode;
};

export default async function BookLayout({ params, children }: Props) {
    const { bookname } = params;

    try {
        const res = await api.get(`books/${bookname}`);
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
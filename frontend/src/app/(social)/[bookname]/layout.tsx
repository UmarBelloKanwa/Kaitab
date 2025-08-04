import * as React from "react";
import { notFound } from 'next/navigation';
//import { createApi } from "@/lib/api";
import { BookProvider } from "@/context/social/BookPageContext";
//import { BookResponse } from "@/types/social";
//import { toCamel } from "@/lib/utils";
//import getAllCookies from "@/lib/utils/readCookies";


type Params = Promise<{ bookname: string }>

export default async function BookLayout(props: { params: Params, children: React.ReactNode }) {
    // const params = await props.params;
    //const bookname = params.bookname;
    const children = props.children;

    try {
        // const cookieHeader = await getAllCookies();
        // const api = createApi(cookieHeader);
        // const res = await api.get(`book/${bookname}`);
        // const book: BookResponse = toCamel(res) as BookResponse;
        const book = {};

        return (
            <BookProvider book={book}>
                {children}
            </BookProvider>
        );
    } catch {
        return notFound();
    }
}
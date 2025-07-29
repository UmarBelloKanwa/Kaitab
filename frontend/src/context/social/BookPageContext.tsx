'use client';

import { createContext, useContext, useEffect } from 'react';

type AuthFlowContextType = {
    book: any | null;
};

const BookContext = createContext<AuthFlowContextType | undefined>(undefined);

export const BookProvider = ({
    children,
    book = null
}: {
    children: React.ReactNode;
    book: any | null;
}) => {

    return (
        <BookContext.Provider value={{ book }}>
            {children}
        </BookContext.Provider>
    );
};

export const useBook = (): AuthFlowContextType => {
    const context = useContext(BookContext);
    if (!context) throw new Error('An unexpected internal error occured');
    return context;
};

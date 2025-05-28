'use client';
import { createContext, useContext, useState } from 'react';

type ContactContextType = {
    contact: string | null;
    setContact: (value: string) => void;
};

const ContactContext = createContext<ContactContextType | undefined>(undefined);

export const ContactProvider = ({
    children,
    initialContact,
}: {
    children: React.ReactNode;
    initialContact: string | null;
}) => {
    const [contact, updateContact] = useState(initialContact);

    const setContact = async (value: string): Promise<void> => {
        const res = await fetch('/api/contact', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ contact: value }),
        });

        updateContact(value); // this updates the context
        // Note: we're not returning anything explicitly, so Promise<void>
    };


    return (
        <ContactContext.Provider value={{ contact, setContact }}>
            {children}
        </ContactContext.Provider>
    );
};

export const useContact = () => {
    const ctx = useContext(ContactContext);
    if (!ctx) throw new Error('useContact must be used within a ContactProvider');
    return ctx;
};

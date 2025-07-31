"use server";

import { cookies } from "next/headers";
import { COOKIE_NAME } from '@/i18n/config';


export async function readLangCookie() {
    const cookieStore = await cookies();
    const locale: string = cookieStore.get(COOKIE_NAME)?.value || "en";
    return locale;
}

export default async function getAllCookiesAsString() {
    const cookieStore = await cookies();
    const allCookies = cookieStore.getAll();

    return allCookies.map(({ name, value }) => `${name}=${value}`).join('; ');
}
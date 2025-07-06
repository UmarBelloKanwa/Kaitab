import enJson from "./en.json";
import arJson from "./ar.json";

export default async function getApiErrorMessages(locale: string) {
    const msgs = (await import(`./${locale}.json`)).default;

    return {
        "apiError": {
            ...msgs,
        }
    }
};

export function getApiErrorMessagesClient(locale: string) {
    const messages = { en: enJson, ar: arJson }[locale];
    return {
        "apiError": {
            ...messages,
        }
    }
};
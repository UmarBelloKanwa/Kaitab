export default async function getAuthMessages(locale: string) {
    const sharedMessages = (await import(`./global/${locale}.json`)).default;
    const signupMessages = (await import(`./signup/${locale}.json`)).default;
    const loginMessages = (await import(`./login/${locale}.json`)).default;
    const resetPasswordMessages = (await import(`./reset-password/${locale}.json`)).default;

    return {
        "auth": {
            ...sharedMessages,
            ...signupMessages,
            ...loginMessages,
            ...resetPasswordMessages
        }
    }
};
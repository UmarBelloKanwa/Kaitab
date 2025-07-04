export default async function getAuthMessages(locale: string) {
    const signupMessages = (await import(`@messages/auth/signup/${locale}.json`)).default
    const loginMessages = (await import(`@messages/auth/login/${locale}.json`)).default;
    const resetPasswordMessages = (await import(`@messages/auth/reset-password/${locale}.json`)).default;

    return {
        ...signupMessages,
        ...loginMessages,
        ...resetPasswordMessages
    }
};
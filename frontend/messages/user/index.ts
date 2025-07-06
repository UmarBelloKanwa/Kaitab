export default async function getUserMessages(locale: string) {
    const userInfoMessages = (await import(`./user-info/${locale}.json`)).default;
    const userInterestMessages = (await import(`./user-interests/${locale}.json`)).default;

    return {
        "user": {
            ...userInfoMessages,
            ...userInterestMessages,
        }
    }
};
export default async function getUserMessages(locale: string) {
    const userInfoMessages = (await import(`./user-info/${locale}.json`)).default;
    const userTopicMessages = (await import(`./user-topics/${locale}.json`)).default;

    return {
        "user": {
            ...userInfoMessages,
            ...userTopicMessages,
        }
    }
};
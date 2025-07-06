import { getRequestConfig } from 'next-intl/server';
import { getUserLocale } from '@services/locale';
import getAuthMessages from '@messages/auth';
import getUserMessages from "@messages/user";

export default getRequestConfig(async () => {
  const locale = await getUserLocale();
  const authMessages = await getAuthMessages(locale);
  const userMessages = await getUserMessages(locale);


  const messages = {
    ...authMessages,
    ...userMessages
  };

  return {
    locale,
    messages
  };
});

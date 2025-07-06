import { getRequestConfig } from 'next-intl/server';
import { getUserLocale } from '@services/locale';
import getAuthMessages from '@messages/auth';
import getUserMessages from "@messages/user";
import getApiError from "@messages/apiError";

export default getRequestConfig(async () => {
  const locale = await getUserLocale();

  const authMessages = await getAuthMessages(locale);
  const userMessages = await getUserMessages(locale);
  const apiError = await getApiError(locale);


  const messages = {
    ...apiError,
    ...authMessages,
    ...userMessages
  };

  return {
    locale,
    messages
  };
});

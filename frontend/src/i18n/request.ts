import { getRequestConfig } from 'next-intl/server';
import { getUserLocale } from '@services/locale';
import getAuthMessages from '@messages/auth';

export default getRequestConfig(async () => {
  const locale = await getUserLocale();
  const authMessages = await getAuthMessages(locale);

  const messages = {
    ...authMessages
  };

  return {
    locale,
    messages
  };
});

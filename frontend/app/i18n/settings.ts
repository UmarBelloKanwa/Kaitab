export const fallbackLng: string = 'en';
export const languages: string[] = [fallbackLng, 'ar'];
export const defaultNS: string = 'translation';
export const cookieName: string = 'i18next';
export const headerName: string = 'x-i18next-current-language';

interface I18nOptions {
  debug?: boolean;
  supportedLngs: string[];
  fallbackLng: string;
  lng: string;
  fallbackNS: string;
  defaultNS: string;
  ns: string | string[];
}

export function getOptions(lng: string = fallbackLng, ns: string | string[] = defaultNS): I18nOptions {
  return {
    // debug: true,
    supportedLngs: languages,
    fallbackLng,
    lng,
    fallbackNS: defaultNS,
    defaultNS,
    ns,
  };
}

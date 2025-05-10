'use client';

import i18next from './i18next';
import { useParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { useTranslation, UseTranslationOptions } from 'react-i18next';

const runsOnServerSide = typeof window === 'undefined';

interface UseTOptions extends UseTranslationOptions<string> {
  keyPrefix?: string;
}

export function useT(ns: string | string[] | undefined, options?: UseTOptions) {
  const params = useParams<{ lng: string }>(); // Typing the `lng` parameter
  if (!params || typeof params.lng !== 'string') {
    throw new Error('useT is only available inside /app/[lng]');
  }
  const { lng } = params;
  
  if (runsOnServerSide && i18next.resolvedLanguage !== lng) {
    i18next.changeLanguage(lng);
  } else {
    const [activeLng, setActiveLng] = useState<string>(i18next.resolvedLanguage || 'en');
    
    useEffect(() => {
      if (activeLng === i18next.resolvedLanguage) return;
      setActiveLng(i18next.resolvedLanguage || 'en');
    }, [activeLng, i18next.resolvedLanguage]);

    useEffect(() => {
      if (!lng || i18next.resolvedLanguage === lng) return;
      i18next.changeLanguage(lng);
    }, [lng, i18next]);
  }

  return useTranslation(ns, options);
}

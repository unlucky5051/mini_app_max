/** Когда показывать нативную кнопку «Назад» в шапке Max. */
export const shouldShowNativeBackButton = (pathname: string): boolean => {
  const normalized = pathname.replace(/\/+$/, '') || '/';
  return normalized !== '/' && normalized !== '/error';
};

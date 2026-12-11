import * as React from 'react';
import { useLocation } from 'react-router';

import { useRouterStore } from 'store/hooks';
import { shouldShowNativeBackButton } from 'utils/backButtonVisibility';

export { shouldShowNativeBackButton } from 'utils/backButtonVisibility';

export const useNativeBackButton = () => {
  const location = useLocation();
  const { goBack } = useRouterStore();

  const shouldBackButtonShow = shouldShowNativeBackButton(location.pathname);

  const handleBack = React.useCallback(() => {
    goBack();
  }, [goBack]);

  React.useEffect(() => {
    let cancelled = false;
    let retryTimer: number | undefined;
    let reassertTimer: number | undefined;
    let tries = 0;

    const onBack = () => handleBack();

    const apply = () => {
      if (cancelled) {
        return;
      }

      const backButton = window.WebApp?.BackButton;

      if (!backButton) {
        // Bridge может подняться чуть позже ready()/скрипта
        if (tries < 40) {
          tries += 1;
          retryTimer = window.setTimeout(apply, 50);
        }
        return;
      }

      if (shouldBackButtonShow) {
        backButton.show();
        backButton.onClick(onBack);
        // Хост иногда сбрасывает кнопку сразу после смены URL — повторно показать
        reassertTimer = window.setTimeout(() => {
          if (!cancelled && shouldBackButtonShow) {
            window.WebApp?.BackButton?.show();
          }
        }, 100);
      } else {
        backButton.hide();
      }
    };

    apply();

    const reassert = () => {
      if (cancelled || !shouldBackButtonShow) {
        return;
      }
      window.WebApp?.BackButton?.show();
    };

    document.addEventListener('visibilitychange', reassert);
    window.addEventListener('pageshow', reassert);

    return () => {
      cancelled = true;
      if (retryTimer !== undefined) {
        window.clearTimeout(retryTimer);
      }
      if (reassertTimer !== undefined) {
        window.clearTimeout(reassertTimer);
      }
      document.removeEventListener('visibilitychange', reassert);
      window.removeEventListener('pageshow', reassert);

      const backButton = window.WebApp?.BackButton;
      if (!backButton) {
        return;
      }

      backButton.offClick(onBack);
      if (!shouldBackButtonShow) {
        backButton.hide();
      }
    };
  }, [handleBack, location.pathname, shouldBackButtonShow]);

  return { shouldBackButtonShow, handleBack };
};

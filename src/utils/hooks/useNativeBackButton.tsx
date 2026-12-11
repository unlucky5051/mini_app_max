import * as React from 'react';
import { useLocation } from 'react-router';

import { useRouterStore } from 'store/hooks';
import { shouldShowNativeBackButton } from 'utils/backButtonVisibility';

export { shouldShowNativeBackButton } from 'utils/backButtonVisibility';

/**
 * Нативная BackButton в шапке Max.
 * Работает стабильно с createMemoryRouter (URL WebView не меняется).
 */
export const useNativeBackButton = () => {
  const location = useLocation();
  const { goBack } = useRouterStore();

  const shouldBackButtonShow = shouldShowNativeBackButton(location.pathname);

  const handleBack = React.useCallback(() => {
    goBack();
  }, [goBack]);

  React.useEffect(() => {
    const backButton = window.WebApp?.BackButton;

    if (!backButton) {
      return;
    }

    const onBack = () => handleBack();

    if (shouldBackButtonShow) {
      backButton.show();
      backButton.onClick(onBack);
    } else {
      backButton.hide();
    }

    return () => {
      backButton.offClick(onBack);
      if (!shouldBackButtonShow) {
        backButton.hide();
      }
    };
  }, [handleBack, shouldBackButtonShow]);

  return { shouldBackButtonShow, handleBack };
};

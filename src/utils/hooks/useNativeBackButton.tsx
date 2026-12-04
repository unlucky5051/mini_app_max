import * as React from 'react';
import { useLocation } from 'react-router';

import { ERoutePath } from 'config/router';
import { useRouterStore } from 'store/hooks';

const BACK_BUTTON_EXCLUDE_PATHS: string[] = [ERoutePath.root, ERoutePath.error];

export const useNativeBackButton = () => {
  const location = useLocation();
  const { goBack } = useRouterStore();

  // Если потребуется добавить в исключения динамические роуты,
  // то определение текущего ERoutePath нужно будет доработать
  const path = location.pathname as ERoutePath;

  const shouldBackButtonShow = !BACK_BUTTON_EXCLUDE_PATHS.includes(path);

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
    // pathname — чтобы на каждом переходе заново вызывать show()
    // (иначе при true→true эффект не срабатывает, а хост после смены URL сбрасывает кнопку)
  }, [handleBack, location.pathname, shouldBackButtonShow]);

  return { shouldBackButtonShow, handleBack };
};

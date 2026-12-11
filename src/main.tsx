import 'core-js/stable';
import 'regenerator-runtime/runtime';

import * as React from 'react';
import { createRoot } from 'react-dom/client';

import fixActive from 'utils/fixActive';

import '@vkontakte/vkui/dist/vkui.css';
import '@maxhub/max-ui/dist/styles.css';
import './styles/global.scss';

import App from './App';

const startApp = () => {
  // Иначе при DOMContentLoaded ready() не вызывался — хост игнорирует BackButton.show()
  window.WebApp?.ready?.();
  fixActive();

  createRoot(document.getElementById('root')!).render(
    <React.StrictMode>
      <App />
    </React.StrictMode>
  );
};

if (document.readyState === 'loading') {
  document.addEventListener('DOMContentLoaded', startApp);
} else {
  startApp();
}

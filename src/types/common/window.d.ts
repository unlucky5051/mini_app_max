import type { MaxWebApp } from './max';

declare global {
  interface Window {
    WebApp?: MaxWebApp;
    _tmr: any[];
  }

  /** MAX Bridge, инжектится скриптом max-web-app.js */
  const WebApp: MaxWebApp;
}

export {};

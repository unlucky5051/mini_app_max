import type { MaxWebApp } from './max';

declare global {
  interface Window {
    WebApp?: MaxWebApp;
    _tmr: any[];
  }
}

export {};

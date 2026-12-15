import { TServiceType } from 'types/config';

export const openService = (type: TServiceType, link: string): void => {
  switch (type) {
    case 'channel':
    case 'chatbot':
    case 'miniApp':
      WebApp.openMaxLink(link);
      break;
    case 'site':
    case 'form':
      WebApp.openLink(link);
      break;
  }
};

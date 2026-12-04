import { TChannel, TService } from 'types/config';

/** Подпапка в `static/static/` для локальных иконок в конфиге */
export type TIconFolder = 'categories' | 'channels' | 'services';

/**
 * Локальная иконка в JSON — имя файла (`icon.png`) в соответствующей папке
 * или относительный путь (`categories/custom.png`) для особых случаев.
 */
export const resolveIconUrl = (
  icon: string | undefined,
  folder: TIconFolder
): string | undefined => {
  if (!icon) {
    return undefined;
  }

  if (icon.startsWith('http://') || icon.startsWith('https://')) {
    return icon;
  }

  if (icon.includes('/')) {
    return `/static/${icon}`;
  }

  return `/static/${folder}/${icon}`;
};

/** Иконка элемента из списка «сервисы + каналы» (разные каталоги статики). */
export const resolveServiceItemIconUrl = (
  item: {
    id: string;
    icon?: string;
  },
  channelIds: Set<string>
): string | undefined =>
  resolveIconUrl(item.icon, channelIds.has(item.id) ? 'channels' : 'services');

export type { TChannel, TService };

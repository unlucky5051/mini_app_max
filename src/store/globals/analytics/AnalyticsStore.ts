import { EErrorType } from '../error/types';
import { IRootStore } from '../root/declarations';

import { MyTrackerAdapter, YandexMetrikaAdapter } from './adapters';
import { IAnalyticsAdapter } from './adapters/types';
import { EAnalyticsEvent } from './config';
import { IAnalyticsStore } from './declaration';
import { TAnalyticsPage } from './types';

class AnalyticsStore implements IAnalyticsStore {
  private readonly _adapters: IAnalyticsAdapter[] = [];
  private _initialized = false;

  constructor(private readonly _rootStore: IRootStore) {}

  readonly init = (): void => {
    // Скрипты метрик в DOM не снимаются — повторный init на reload не нужен.
    if (this._initialized) {
      return;
    }
    this._initialized = true;
    this._adapters.length = 0;

    const { analytics } = this._rootStore.regionConfigStore.config;

    if (analytics.mytracker.enabled && analytics.mytracker.trackerId) {
      this._adapters.push(new MyTrackerAdapter(analytics.mytracker.trackerId));
    }

    if (analytics.yandexMetrika.enabled && analytics.yandexMetrika.counterId) {
      this._adapters.push(new YandexMetrikaAdapter(analytics.yandexMetrika.counterId));
    }

    this._adapters.forEach((adapter) => adapter.init());
    this._sendEvent(EAnalyticsEvent.appOpen);
  };

  readonly sendPage = ({ path }: TAnalyticsPage): void => {
    try {
      const url = `${location.origin}${path}`;

      this._adapters.forEach((adapter) => adapter.sendPage(url));
    } catch (e: unknown) {
      this._rootStore.errorStore.error(e, {
        type: EErrorType.ANALYTICS,
        extra: 'sendPage error',
        path: path ?? '',
      });
    }
  };

  readonly sendSearchQuery = (query: string): void => {
    this._sendEvent(EAnalyticsEvent.searchQuery, { query });
  };

  readonly sendSearchEmpty = (query: string): void => {
    this._sendEvent(EAnalyticsEvent.searchEmpty, { query });
  };

  readonly sendServiceClick = (serviceId: string, categoryId?: string): void => {
    const service = this._rootStore.regionConfigStore.findServiceOrChannel(serviceId);

    this._sendEvent(EAnalyticsEvent.serviceClick, {
      serviceId,
      serviceName: service?.name ?? '',
      categoryId,
    });
  };

  readonly sendServiceOpen = (serviceId: string): void => {
    const service = this._rootStore.regionConfigStore.findServiceOrChannel(serviceId);

    this._sendEvent(EAnalyticsEvent.serviceOpen, {
      serviceId,
      serviceType: service?.type ?? '',
      link: service?.link ?? '',
    });
  };

  readonly sendCategoryClick = (categoryId: string): void => {
    const category = this._rootStore.regionConfigStore.config.categories.find(
      (c) => c.id === categoryId
    );

    this._sendEvent(EAnalyticsEvent.categoryClick, {
      categoryId,
      categoryName: category?.name ?? '',
    });
  };

  readonly sendChannelClick = (channelId: string): void => {
    const channel = this._rootStore.regionConfigStore.config.channels.find(
      (c) => c.id === channelId
    );

    this._sendEvent(EAnalyticsEvent.channelClick, {
      channelName: channel?.name ?? '',
      link: channel?.link ?? '',
    });
  };

  readonly sendSupportClick = (supportType: string, link: string): void => {
    this._sendEvent(EAnalyticsEvent.supportClick, { supportType, link });
  };

  private readonly _sendEvent = (
    event: EAnalyticsEvent,
    params?: Record<string, unknown>
  ): void => {
    try {
      this._adapters.forEach((adapter) => adapter.sendEvent(event, params));
    } catch (e: unknown) {
      this._rootStore.errorStore.error(e, {
        type: EErrorType.ANALYTICS,
        extra: 'sendEvent error',
        event,
      });
    }
  };
}

export default AnalyticsStore;

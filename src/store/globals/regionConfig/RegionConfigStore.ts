import { action, computed, makeObservable, observable } from 'mobx';

import { regionConfigUrl } from 'config/api';
import { TChannel, TRegionConfig, TService } from 'types/config';

import { IRegionConfigStore } from './declaration';

const EMPTY_CONFIG: TRegionConfig = {
  channels: [],
  categories: [],
  services: [],
  support: {},
  analytics: {
    mytracker: { enabled: false, trackerId: '' },
    yandexMetrika: { enabled: false, counterId: '' },
  },
};

type TPrivateFields = '_config' | '_isLoaded' | '_setConfig' | '_setLoaded';

class RegionConfigStore implements IRegionConfigStore {
  private _config: TRegionConfig = EMPTY_CONFIG;
  private _isLoaded = false;

  constructor() {
    makeObservable<this, TPrivateFields>(this, {
      _config: observable.ref,
      _isLoaded: observable,
      _setConfig: action.bound,
      _setLoaded: action.bound,
      config: computed,
      channelIds: computed,
      isLoaded: computed,
    });
  }

  get config(): TRegionConfig {
    return this._config;
  }

  get channelIds(): Set<string> {
    return new Set(this._config.channels.map((c) => c.id));
  }

  get isLoaded(): boolean {
    return this._isLoaded;
  }

  readonly load = async (): Promise<boolean> => {
    try {
      const response = await fetch(regionConfigUrl(), {
        signal: AbortSignal.timeout(15_000),
      });

      if (!response.ok) {
        throw new Error(`Failed to load region config: ${response.status}`);
      }

      const data = (await response.json()) as TRegionConfig;

      if (!isRegionConfig(data)) {
        throw new Error('Invalid region config payload');
      }

      this._setConfig(data);
      this._setLoaded(true);

      return true;
    } catch (error) {
      this._setLoaded(false);
      throw error;
    }
  };

  readonly findServiceOrChannel = (id: string): TService | TChannel | undefined =>
    this._config.services.find((s) => s.id === id) ??
    this._config.channels.find((c) => c.id === id);

  readonly reset = (): void => {
    this._setConfig(EMPTY_CONFIG);
    this._setLoaded(false);
  };

  private readonly _setConfig = (config: TRegionConfig): void => {
    this._config = config;
  };

  private readonly _setLoaded = (value: boolean): void => {
    this._isLoaded = value;
  };
}

const isRegionConfig = (value: unknown): value is TRegionConfig => {
  if (!value || typeof value !== 'object') {
    return false;
  }

  const data = value as Partial<TRegionConfig>;

  return (
    Array.isArray(data.channels) &&
    Array.isArray(data.categories) &&
    Array.isArray(data.services) &&
    typeof data.support === 'object' &&
    data.support !== null &&
    typeof data.analytics === 'object' &&
    data.analytics !== null &&
    typeof data.analytics.mytracker === 'object' &&
    data.analytics.mytracker !== null &&
    typeof data.analytics.yandexMetrika === 'object' &&
    data.analytics.yandexMetrika !== null
  );
};

export default RegionConfigStore;

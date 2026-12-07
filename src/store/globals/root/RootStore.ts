import { ERoutePath } from 'config/router';
import { SnackbarStore } from 'store/globals/snackbar';
import { AppStateModel } from 'store/models/AppStateModel';
import { parseServiceStartParam, readLaunchStartParam } from 'utils/deeplink';
import { initStoreContext } from 'utils/initStoreContext';

import { AnalyticsStore } from '../analytics';
import { IAnalyticsStore } from '../analytics/declaration';
import { AppParamsStore } from '../appParams';
import { IAppParamsStore } from '../appParams/declarations';
import { ErrorStore } from '../error';
import { IErrorStore } from '../error/declaration';
import { EErrorType } from '../error/types';
import { RegionConfigStore } from '../regionConfig';
import { IRegionConfigStore } from '../regionConfig/declaration';
import { RouterStore } from '../router';
import { IRouterStore } from '../router/declarations';
import { ISnackbarStore } from '../snackbar/declarations';

import { IRootStore } from './declarations';
import { TRootStoreInitProps } from './types';

class RootStore implements IRootStore {
  readonly appState: AppStateModel = new AppStateModel();
  readonly appParamsStore: IAppParamsStore = new AppParamsStore();
  readonly routerStore: IRouterStore = new RouterStore(this);
  readonly snackbarStore: ISnackbarStore = new SnackbarStore();
  readonly regionConfigStore: IRegionConfigStore = new RegionConfigStore();
  readonly analyticsStore: IAnalyticsStore = new AnalyticsStore(this);
  readonly errorStore: IErrorStore = new ErrorStore();
  readonly reload = () => {
    this.regionConfigStore.reset();
    this.appState.reset();
  };

  private static readonly _MIN_LOADER_DISPLAY_MS = 800;

  readonly init = async (initProps: TRootStoreInitProps): Promise<boolean> => {
    if (!this.appState.initial) {
      return true;
    }

    this.appState.setLoading();

    const loaderTimer = new Promise((r) => setTimeout(r, RootStore._MIN_LOADER_DISPLAY_MS));

    this.appParamsStore.setInitData(initProps.initData);
    this.errorStore.init();

    try {
      await this.regionConfigStore.load();
      await this.routerStore.init(initProps.navigate);

      this.analyticsStore.init();

      const deepServiceId = parseServiceStartParam(readLaunchStartParam());
      if (deepServiceId && this.regionConfigStore.findServiceOrChannel(deepServiceId)) {
        this.routerStore.replace(ERoutePath.service, {
          dynamicParams: { serviceId: deepServiceId },
        });
      } else {
        this.routerStore.replace(ERoutePath.root);
      }

      await loaderTimer;

      this.appState.setLoadedSuccessfully();

      return true;
    } catch (error) {
      this.errorStore.error(error, { type: EErrorType.REGION_CONFIG, extra: 'init load failed' });
      await loaderTimer;
      this.appState.setLoadedWithError();

      return false;
    }
  };

  readonly destroy = (): void => {
    this.routerStore.destroy();
  };
}

export type TRootStoreType = IRootStore;

export const {
  store: rootStore,
  StoreContext: RootStoreContext,
  StoreProvider: RootStoreProvider,
  useStoreContext: useRootStore,
} = initStoreContext(() => new RootStore(), 'rootStore');

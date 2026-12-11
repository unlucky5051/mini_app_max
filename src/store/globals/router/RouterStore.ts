import { IReactionDisposer } from 'mobx';
import { NavigateFunction, type NavigateOptions } from 'react-router';

import { ERoutePath } from 'config/router';
import { IGlobalStore } from 'store/interfaces';
import { getHistoryIdx, setMemoryHistoryIdx } from 'utils/getHistoryIdx';

import { IRootStore } from '../root/declarations';

import { IRouterStore } from './declarations';
import { TNavigateOptions } from './types';

export class RouterStore implements IGlobalStore, IRouterStore {
  private _navigate: NavigateFunction | null = null;
  private _reactions: IReactionDisposer[] = [];
  constructor(public readonly rootStore: IRootStore) {}

  readonly init = (navigate: NavigateFunction): Promise<boolean> => {
    this._navigate = navigate;
    setMemoryHistoryIdx(0);

    return Promise.resolve(true);
  };

  readonly destroy = (): void => {
    this._reactions.forEach((dispose) => dispose());
  };

  readonly push = (to: ERoutePath, options?: TNavigateOptions) => {
    this._navigateToRoute(to, options);
  };

  /**
   * Заменяет текущий маршрут без добавления в историю и сбрасывает счётчик вложенности.
   */
  readonly replaceWithReset = (to: ERoutePath, options?: NavigateOptions) => {
    setMemoryHistoryIdx(0);
    this._navigate?.(to, {
      ...options,
      replace: true,
    });
  };

  readonly replace = (to: ERoutePath, options?: TNavigateOptions) => {
    this._navigateToRoute(to, {
      ...options,
      isReplace: true,
    });
  };

  readonly goBack = () => {
    if (getHistoryIdx() <= 0) {
      this.replaceWithReset(ERoutePath.root);
      return;
    }
    setMemoryHistoryIdx(getHistoryIdx() - 1);
    this._navigate?.(-1);
  };

  readonly setHash = (_hash: string) => {
    // Memory-router: не трогаем window.location — иначе Max сбрасывает BackButton
  };

  private readonly _navigateToRoute = (
    to: ERoutePath,
    options?: TNavigateOptions & {
      isReplace?: boolean;
    }
  ) => {
    const path = options?.dynamicParams
      ? this._replaceDynamicPathParams(to, options.dynamicParams)
      : to;

    if (!options?.isReplace) {
      setMemoryHistoryIdx(getHistoryIdx() + 1);
    }

    this._navigate?.(path, {
      ...options?.navigateOptions,
      state: options?.state,
      replace: options?.isReplace,
    });
  };

  private readonly _replaceDynamicPathParams = (
    path: ERoutePath,
    params: Record<string, string | number>
  ): string => {
    return path.split('/').reduce((acc: string, part: string) => {
      if (part.startsWith(':')) {
        const paramName = part.slice(1);

        return acc.replace(part, params[paramName]?.toString() ?? '');
      }

      return acc;
    }, path);
  };
};

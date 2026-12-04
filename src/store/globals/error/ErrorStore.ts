import { IErrorStore } from './declaration';
import { TCommonErrorData } from './types';

class ErrorStore implements IErrorStore {
  readonly init = (): void => {};

  readonly error = (_error: unknown, _data?: TCommonErrorData): void => {};
}

export default ErrorStore;

export enum EErrorType {
  ANALYTICS = 'analytics',
  RENDER = 'render',
  ROUTER = 'router',
  REGION_CONFIG = 'region_config',
}

export type TCommonErrorData = Record<string, string | number | boolean>;

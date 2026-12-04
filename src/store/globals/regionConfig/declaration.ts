import { TChannel, TRegionConfig, TService } from 'types/config';

export interface IRegionConfigStore {
  readonly config: TRegionConfig;
  readonly channelIds: Set<string>;
  readonly isLoaded: boolean;
  readonly load: () => Promise<boolean>;
  readonly findServiceOrChannel: (id: string) => TService | TChannel | undefined;
  readonly reset: () => void;
}

import { computed, makeObservable } from 'mobx';

import { TChipItem } from 'components/standalone/ChipsTrack';
import { IRootStore } from 'store/globals/root/declarations';
import { ILocalStore } from 'store/interfaces';
import ValueModel from 'store/models/ValueModel/ValueModel';

import { CategoryFiltersStore } from './CategoryFiltersStore';
import { ALL_CATEGORY_ID } from './CategoryFiltersStore/config';
import { filterByCategory } from './utils';

const ALL_SERVICES_LABEL = 'Все сервисы';

type TPrivateFields = '_baseServices' | '_categoriesWithItems';

export class CategoryPageStore implements ILocalStore {
  readonly categoryId = new ValueModel<string | undefined>(undefined);
  readonly filtersStore: CategoryFiltersStore;

  constructor(
    categoryId: string | undefined,
    initialQuery: string | undefined,
    private readonly _rootStore: IRootStore,
    initialSelectedCategoryId?: string
  ) {
    this.categoryId.setValue(categoryId);

    const { sendSearchQuery, sendSearchEmpty } = _rootStore.analyticsStore;

    this.filtersStore = new CategoryFiltersStore({
      getBaseItems: () => this._baseServices,
      initialQuery,
      initialSelectedCategoryId,
      onSearch: sendSearchQuery,
      onSearchEmpty: sendSearchEmpty,
    });

    makeObservable<CategoryPageStore, TPrivateFields>(this, {
      _baseServices: computed,
      _categoriesWithItems: computed,
      categoryFilterChipItems: computed,
      categoryName: computed,
      isAllCategories: computed,
    });
  }

  get isAllCategories(): boolean {
    return !this.categoryId.value;
  }

  get categoryName(): string {
    const { categories } = this._rootStore.regionConfigStore.config;

    if (this.categoryId.value) {
      const cat = categories.find((c) => c.id === this.categoryId.value);

      return cat?.name ?? '';
    }

    return ALL_SERVICES_LABEL;
  }

  get categoryFilterChipItems(): TChipItem[] {
    return [
      { id: ALL_CATEGORY_ID, label: 'Все' },
      ...this._categoriesWithItems.map((cat) => ({ id: cat.id, label: cat.name })),
    ];
  }

  private get _categoriesWithItems() {
    const { services, channels, categories } = this._rootStore.regionConfigStore.config;
    const allItems = [...services, ...channels];

    return categories.filter((cat) =>
      allItems.some((item) => item.category_ids?.includes(cat.id))
    );
  }

  private get _baseServices() {
    const { services, channels } = this._rootStore.regionConfigStore.config;
    const allItems = [...services, ...channels];

    return this.categoryId.value ? filterByCategory(allItems, this.categoryId.value) : allItems;
  }

  destroy = (): void => {
    this.categoryId.reset();
    this.filtersStore.destroy();
  };
}

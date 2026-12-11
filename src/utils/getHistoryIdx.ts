/**
 * Индекс in-memory истории (createMemoryRouter).
 * window.history при memory-router не обновляется — счётчик ведёт RouterStore.
 */
let memoryHistoryIdx = 0;

export const getHistoryIdx = (): number => memoryHistoryIdx;

export const setMemoryHistoryIdx = (idx: number): void => {
  memoryHistoryIdx = Math.max(0, idx);
};

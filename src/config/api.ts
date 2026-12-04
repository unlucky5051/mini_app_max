/** Базовый URL API. В dev при пустом значении работает Vite proxy `/api` → backend. */
export const API_BASE_URL = (process.env.VITE_API_BASE_URL ?? '').replace(/\/$/, '');

export const regionConfigUrl = (): string =>
  API_BASE_URL ? `${API_BASE_URL}/api/region` : '/api/region';

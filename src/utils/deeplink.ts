/** Deeplink из бота: startapp=service_<id> → карточка /service/:serviceId */

const SERVICE_PAYLOAD_RE = /^service_(.+)$/i;

export function parseServiceStartParam(raw: string | undefined | null): string | null {
  const value = (raw || '').trim();
  if (!value) return null;
  const match = value.match(SERVICE_PAYLOAD_RE);
  if (!match) return null;
  const id = match[1].trim();
  return id || null;
}

/** start_param из MAX Bridge или ?startapp= из URL (локальная отладка). */
export function readLaunchStartParam(): string | undefined {
  const fromBridge: unknown = window.WebApp?.initDataUnsafe?.start_param;
  if (typeof fromBridge === 'string' && fromBridge.trim()) {
    return fromBridge.trim();
  }

  try {
    return new URLSearchParams(window.location.search).get('startapp') || undefined;
  } catch {
    return undefined;
  }
}

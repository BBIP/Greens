const defaultBaseUrl = import.meta.env?.VITE_API_BASE_URL ?? '';

export function apiUrl(path, baseUrl = defaultBaseUrl) {
  if (!path.startsWith('/')) {
    throw new Error('API path must start with "/"');
  }

  const normalizedBaseUrl = baseUrl.trim().replace(/\/+$/, '');
  return `${normalizedBaseUrl}${path}`;
}

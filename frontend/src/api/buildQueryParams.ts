import type { QueryPayload } from '../types/query.types';

function cleanFilterEntries(filters: Record<string, unknown>): Record<string, unknown> {
  const cleaned: Record<string, unknown> = {};

  for (const [key, value] of Object.entries(filters)) {
    if (value === undefined || value === '') continue;

    if (value !== null && typeof value === 'object' && !Array.isArray(value)) {
      const cleanedOperators = Object.fromEntries(
        Object.entries(value as Record<string, unknown>).filter(
          ([, opValue]) => opValue !== undefined && opValue !== ''
        )
      );

      if (Object.keys(cleanedOperators).length > 0) {
        cleaned[key] = cleanedOperators;
      }
      continue;
    }

    cleaned[key] = value;
  }

  return cleaned;
}

export function buildQueryParams<T>(
  query: QueryPayload<T> = {}
): Record<string, string | number> {
  const params: Record<string, string | number> = {};

  if (query.filters) {
    const cleanFilters = cleanFilterEntries(query.filters);
    if (Object.keys(cleanFilters).length > 0) {
      params.filters = JSON.stringify(cleanFilters);
    }
  }

  if (query.columns && query.columns.length > 0) {
    params.columns = query.columns.map(String).join(',');
  }

  if (query.sort && query.sort.length > 0) {
    params.sort = query.sort
      .map((item) => `${String(item.field)}:${item.direction}`)
      .join(',');
  }

  if (query.page !== undefined) {
    params.page = query.page;
  }

  if (query.limit !== undefined) {
    params.limit = query.limit;
  }

  return params;
}

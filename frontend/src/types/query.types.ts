export type SortDirection = 'asc' | 'desc';

export interface FilterOperators<T> {
  eq?: T;
  ne?: T;
  gt?: T;
  gte?: T;
  lt?: T;
  lte?: T;
  in?: T[];
  nin?: T[];
  contains?: string;
}

export type FilterValue<T> = T | FilterOperators<T>;

export type FilterCriteria<T> = {
  [K in keyof T]?: FilterValue<T[K]>;
} & Record<string, unknown>;

export interface SortOption<T> {
  field: keyof T | string;
  direction: SortDirection;
}

export interface QueryPayload<T> {
  filters?: FilterCriteria<T>;
  columns?: Array<keyof T | string>;
  sort?: SortOption<T>[];
  page?: number;
  limit?: number;
}

export interface PaginatedResult<T> {
  data: T[];
  total: number;
  page: number;
  limit: number;
  totalPages: number;
}

import { useCallback, useEffect, useState } from 'react';
import type { SortOption } from '../types/query.types';

interface UseQueryControlsOptions<T> {
  initialSort?: SortOption<T>;
  initialLimit?: number;
  debounceMs?: number;
}

export const useQueryControls = <T,>({
  initialSort,
  initialLimit = 10,
  debounceMs = 300,
}: UseQueryControlsOptions<T> = {}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [debouncedSearch, setDebouncedSearch] = useState('');
  const [page, setPage] = useState(1);
  const [limit] = useState(initialLimit);
  const [sort, setSort] = useState<SortOption<T> | undefined>(initialSort);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedSearch(searchTerm.trim());
      setPage(1);
    }, debounceMs);

    return () => clearTimeout(timer);
  }, [searchTerm, debounceMs]);

  const handleSearchChange = useCallback((value: string) => {
    setSearchTerm(value);
  }, []);

  const handleToggleSort = useCallback((field: keyof T | string) => {
    setSort((prev) => {
      if (!prev || prev.field !== field) {
        return { field, direction: 'asc' };
      }
      if (prev.direction === 'asc') {
        return { field, direction: 'desc' };
      }
      return undefined;
    });
    setPage(1);
  }, []);

  const resetPage = useCallback(() => {
    setPage(1);
  }, []);

  return {
    searchTerm,
    debouncedSearch,
    page,
    limit,
    sort,
    setPage,
    resetPage,
    handleSearchChange,
    handleToggleSort,
  };
};

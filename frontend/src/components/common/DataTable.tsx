import { ArrowDown, ArrowUp, ArrowUpDown } from 'lucide-react';
import type { ReactNode } from 'react';
import type { SortOption } from '../../types/query.types';
import { AlertBanner } from './AlertBanner';

export interface TableColumn<T> {
  key: string;
  header: string;
  sortField?: keyof T | string;
  render: (item: T) => ReactNode;
}

interface DataTableProps<T> {
  data: T[];
  columns: TableColumn<T>[];
  keyExtractor: (item: T) => string;
  isLoading: boolean;
  errorMessage: string | null;
  emptyMessage?: string;
  sort?: SortOption<T>;
  onToggleSort?: (field: keyof T | string) => void;
}

export const DataTable = <T,>({
  data,
  columns,
  keyExtractor,
  isLoading,
  errorMessage,
  emptyMessage = 'No se encontraron registros.',
  sort,
  onToggleSort,
}: DataTableProps<T>) => {
  if (errorMessage) {
    return <AlertBanner message={errorMessage} />;
  }

  return (
    <div className="overflow-hidden rounded-xl border border-stone-200 bg-white">
      <div className="overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead className="border-b border-stone-200 bg-ivory text-xs font-semibold uppercase tracking-wide text-stone-600">
            <tr>
              {columns.map((col) => {
                const isSorted = col.sortField && sort?.field === col.sortField;
                return (
                  <th key={col.key} className="px-4 py-3">
                    {col.sortField && onToggleSort ? (
                      <button
                        type="button"
                        onClick={() => onToggleSort(col.sortField!)}
                        className="inline-flex items-center gap-1 hover:text-stone-900"
                      >
                        <span>{col.header}</span>
                        {isSorted ? (
                          sort.direction === 'asc' ? (
                            <ArrowUp className="h-3.5 w-3.5 text-forest-900" />
                          ) : (
                            <ArrowDown className="h-3.5 w-3.5 text-forest-900" />
                          )
                        ) : (
                          <ArrowUpDown className="h-3.5 w-3.5 text-stone-400" />
                        )}
                      </button>
                    ) : (
                      col.header
                    )}
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody className="divide-y divide-stone-100">
            {isLoading ? (
              <tr>
                <td colSpan={columns.length} className="px-4 py-10 text-center text-stone-500">
                  Cargando reservas...
                </td>
              </tr>
            ) : data.length === 0 ? (
              <tr>
                <td colSpan={columns.length} className="px-4 py-10 text-center text-stone-500">
                  {emptyMessage}
                </td>
              </tr>
            ) : (
              data.map((item) => (
                <tr key={keyExtractor(item)} className="hover:bg-ivory/70">
                  {columns.map((col) => (
                    <td key={col.key} className="px-4 py-3.5 align-middle text-stone-700">
                      {col.render(item)}
                    </td>
                  ))}
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
};

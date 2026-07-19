'use client';
import { Search } from 'lucide-react';
import { useState } from 'react';

interface Column<T> {
  key: string;
  label: string;
  render?: (item: T) => React.ReactNode;
  sortable?: boolean;
}

interface DataTableProps<T> {
  columns: Column<T>[];
  data: T[];
  keyExtractor: (item: T) => string | number;
  onRowClick?: (item: T) => void;
  searchable?: boolean;
  searchKeys?: string[];
  placeholder?: string;
  emptyMessage?: string;
}

export default function DataTable<T extends Record<string, any>>({
  columns, data, keyExtractor, onRowClick,
  searchable = true, searchKeys, placeholder = 'Search...',
  emptyMessage = 'No results found',
}: DataTableProps<T>) {
  const [search, setSearch] = useState('');

  const filtered = search && searchKeys
    ? data.filter(item =>
        searchKeys.some(key =>
          String(item[key] || '').toLowerCase().includes(search.toLowerCase())
        )
      )
    : data;

  return (
    <div className="bg-white rounded-xl border">
      {searchable && (
        <div className="p-4 border-b">
          <div className="relative max-w-md">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input type="text" placeholder={placeholder} value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-green-500 outline-none" />
          </div>
        </div>
      )}
      <div className="divide-y">
        {filtered.length === 0 ? (
          <div className="p-12 text-center text-gray-500">{emptyMessage}</div>
        ) : (
          filtered.map((item) => (
            <div key={keyExtractor(item)}
              onClick={() => onRowClick?.(item)}
              className={`flex items-center gap-4 p-4 ${onRowClick ? 'cursor-pointer hover:bg-gray-50' : ''}`}
            >
              {columns.map((col) => (
                <div key={col.key} className="flex-1 min-w-0">
                  {col.render ? col.render(item) : <span className="text-sm">{item[col.key]}</span>}
                </div>
              ))}
            </div>
          ))
        )}
      </div>
    </div>
  );
}

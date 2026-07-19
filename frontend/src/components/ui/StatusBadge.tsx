interface StatusBadgeProps {
  status: string;
  size?: 'sm' | 'md';
}

const statusStyles: Record<string, string> = {
  active: 'bg-green-100 text-green-700',
  resolved: 'bg-blue-100 text-blue-700',
  pending: 'bg-yellow-100 text-yellow-700',
  completed: 'bg-green-100 text-green-700',
  sending: 'bg-blue-100 text-blue-700',
  draft: 'bg-gray-100 text-gray-600',
  failed: 'bg-red-100 text-red-700',
  approved: 'bg-green-100 text-green-700',
  rejected: 'bg-red-100 text-red-700',
  processing: 'bg-yellow-100 text-yellow-700',
  true: 'bg-green-100 text-green-700',
  false: 'bg-gray-100 text-gray-600',
  admin: 'bg-purple-100 text-purple-700',
  agent: 'bg-blue-100 text-blue-700',
  user: 'bg-gray-100 text-gray-700',
};

export default function StatusBadge({ status, size = 'sm' }: StatusBadgeProps) {
  const key = status?.toLowerCase() || '';
  const style = Object.entries(statusStyles).find(([k]) => k === key)?.[1] || 'bg-gray-100 text-gray-600';
  return (
    <span className={`${size === 'sm' ? 'text-xs px-2 py-1' : 'text-sm px-3 py-1.5'} ${style} rounded-full capitalize font-medium`}>
      {status}
    </span>
  );
}

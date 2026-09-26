import React from 'react';
import { AlertCircle, Inbox, RefreshCw } from 'lucide-react';

interface ContentStateProps {
  type: 'empty' | 'error';
  title?: string;
  message?: string;
  onRetry?: () => void;
}

export const ContentState: React.FC<ContentStateProps> = ({ type, title, message, onRetry }) => {
  const isError = type === 'error';
  return (
    <section role={isError ? 'alert' : 'status'} aria-live="polite" className="rounded-xl border border-[#c7c4d7] bg-white p-8 text-center">
      {isError ? <AlertCircle aria-hidden="true" className="mx-auto h-6 w-6 text-red-700" /> : <Inbox aria-hidden="true" className="mx-auto h-6 w-6 text-[#565e74]" />}
      <h3 className="mt-3 text-sm font-semibold text-[#0b1c30]">{title ?? (isError ? 'Unable to load data' : 'No data available')}</h3>
      <p className="mt-1 text-xs text-[#565e74]">{message ?? (isError ? 'Check the connection and try again.' : 'Try another mine, region or reporting period.')}</p>
      {isError && onRetry && <button type="button" onClick={onRetry} className="mx-auto mt-4 flex items-center gap-1 rounded bg-[#4338ca] px-3 py-1.5 text-xs font-semibold text-white"><RefreshCw aria-hidden="true" className="h-3.5 w-3.5" />Retry</button>}
    </section>
  );
};

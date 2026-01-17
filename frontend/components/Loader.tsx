"use client";

export default function Loader({ label = "Working…" }: { label?: string }) {
  return (
    <div className="flex items-center gap-2 text-sm text-gray-600">
      <span className="inline-block h-4 w-4 animate-spin rounded-full border border-gray-300 border-t-transparent" />
      <span>{label}</span>
    </div>
  );
}

"use client";

import { useEffect, useState } from "react";

type Props = {
  label: string;
};

export default function RealtimeBadge({ label }: Props) {
  const [active, setActive] = useState(false);

  useEffect(() => {
    const timer = setTimeout(() => setActive(true), 600);
    return () => clearTimeout(timer);
  }, []);

  return (
    <div className="inline-flex items-center gap-2 rounded-full border border-black/5 bg-background-secondary px-3 py-1 text-xs font-semibold text-text-secondary">
      <span className={`h-2 w-2 rounded-full ${active ? "bg-primary" : "bg-text-secondary/40"}`} />
      {label}
    </div>
  );
}

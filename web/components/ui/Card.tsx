import type { HTMLAttributes, ReactNode } from "react";

type Props = HTMLAttributes<HTMLDivElement> & {
  children: ReactNode;
};

export default function Card({ children, className = "", ...props }: Props) {
  return (
    <div
      className={`rounded-lg border border-black/5 bg-background shadow-soft${className ? ` ${className}` : ""}`}
      {...props}
    >
      {children}
    </div>
  );
}

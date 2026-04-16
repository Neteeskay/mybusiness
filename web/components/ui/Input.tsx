import type { InputHTMLAttributes } from "react";

type Props = InputHTMLAttributes<HTMLInputElement>;

export default function Input({ className = "", ...props }: Props) {
  return (
    <input
      className={`w-full rounded-md border border-black/10 bg-background px-4 py-2.5 text-sm text-text-primary shadow-soft outline-none transition duration-200 placeholder:text-text-secondary/70 focus:border-primary focus:ring-2 focus:ring-primary/20${className ? ` ${className}` : ""}`}
      {...props}
    />
  );
}

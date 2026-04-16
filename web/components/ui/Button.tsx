import type { ButtonHTMLAttributes, ReactNode } from "react";

type ButtonVariant = "primary" | "secondary";

type Props = ButtonHTMLAttributes<HTMLButtonElement> & {
  variant?: ButtonVariant;
  fullWidth?: boolean;
  children: ReactNode;
};

const baseClassName =
  "inline-flex items-center justify-center rounded-md px-5 py-2.5 text-sm font-medium transition-all duration-200 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-primary/40 disabled:cursor-not-allowed disabled:border-black/5 disabled:bg-black/5 disabled:text-text-secondary disabled:shadow-none";

const variantClassName: Record<ButtonVariant, string> = {
  primary:
    "bg-primary text-white shadow-soft hover:bg-primary-hover hover:shadow-interactive",
  secondary:
    "border border-black/10 bg-background text-text-primary shadow-soft hover:border-primary/40 hover:bg-background-secondary hover:shadow-interactive",
};

export default function Button({
  variant = "primary",
  fullWidth = false,
  className = "",
  type = "button",
  children,
  ...props
}: Props) {
  return (
    <button
      type={type}
      className={`${baseClassName} ${variantClassName[variant]}${fullWidth ? " w-full" : ""}${className ? ` ${className}` : ""}`}
      {...props}
    >
      {children}
    </button>
  );
}

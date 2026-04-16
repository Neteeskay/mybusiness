import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{js,ts,jsx,tsx,mdx}",
    "./components/**/*.{js,ts,jsx,tsx,mdx}",
    "./lib/**/*.{js,ts,jsx,tsx,mdx}",
    "./stores/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: "#2fc6f6",
        "primary-hover": "#25abd3",
        background: "#ffffff",
        "background-secondary": "#edeef0",
        "text-primary": "#333333",
        "text-secondary": "#525c69",
      },
      fontFamily: {
        sans: ['"Open Sans"', "sans-serif"],
      },
      borderRadius: {
        sm: "8px",
        DEFAULT: "10px",
        md: "10px",
        lg: "10px",
      },
      boxShadow: {
        soft: "0 3px 12px rgba(0, 0, 0, 0.06)",
        interactive: "0 3px 4px rgba(0, 0, 0, 0.08)",
      },
    },
  },
  plugins: [],
};

export default config;

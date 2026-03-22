import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        "bg-primary": "#0b0c0e",
        "bg-surface": "#111214",
        "bg-elevated": "#17191c",
        border: "#ffffff12",
        "text-primary": "#e8e6e1",
        "text-muted": "#6b6a66",
        accent: "#c9a96e",
        "accent-hover": "#e8c98a",
      },
      fontFamily: {
        display: ["Instrument Serif", "Georgia", "serif"],
        body: ["Geist", "system-ui", "sans-serif"],
        mono: ["DM Mono", "Menlo", "monospace"],
      },
      borderRadius: {
        sm: "4px",
        md: "8px",
        lg: "12px",
        xl: "16px",
      },
      boxShadow: {
        subtle: "0 1px 2px rgba(0,0,0,0.3)",
        elevated: "0 4px 12px rgba(0,0,0,0.4)",
        glow: "0 0 20px rgba(201,169,110,0.15)",
      },
      animation: {
        "pulse-slow": "pulse-slow 2s ease-in-out infinite",
      },
      keyframes: {
        "pulse-slow": {
          "0%, 100%": { opacity: "1" },
          "50%": { opacity: "0.4" },
        },
      },
    },
  },
  plugins: [],
};
export default config;

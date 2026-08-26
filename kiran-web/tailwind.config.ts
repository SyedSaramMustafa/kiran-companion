import type { Config } from "tailwindcss";

const config: Config = {
  darkMode: "class",
  content: [
    "./app/**/*.{ts,tsx}",
    "./components/**/*.{ts,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Semantic tokens — backed by CSS variables that flip in dark mode.
        canvas: "rgb(var(--canvas) / <alpha-value>)",
        surface: "rgb(var(--surface) / <alpha-value>)",
        surface2: "rgb(var(--surface-2) / <alpha-value>)",
        ink: "rgb(var(--ink) / <alpha-value>)",

        // Fixed brand + accents (read well on both themes).
        plum: { DEFAULT: "#7C2D54", 600: "#8E3A63", 700: "#6E274A" },
        rose: { DEFAULT: "#E07A9B", soft: "#F6D9E2" },

        // Triage semantics
        urgent: "#D24A3B",
        soon: "#C98410",
        monitor: "#3B82F6",
        safe: "#12A074",
      },
      fontFamily: {
        sans: ["var(--font-inter)", "system-ui", "sans-serif"],
        urdu: ["var(--font-urdu)", "serif"],
      },
      boxShadow: {
        soft: "0 6px 30px -12px rgba(124, 45, 84, 0.30)",
        card: "0 2px 16px -6px rgba(80, 40, 60, 0.18)",
        glow: "0 0 0 1px rgba(224,122,155,0.25), 0 8px 40px -12px rgba(224,122,155,0.45)",
      },
      keyframes: {
        "fade-up": {
          "0%": { opacity: "0", transform: "translateY(10px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        "pop-in": {
          "0%": { opacity: "0", transform: "scale(0.96)" },
          "100%": { opacity: "1", transform: "scale(1)" },
        },
        pulseDot: {
          "0%, 100%": { opacity: "0.3" },
          "50%": { opacity: "1" },
        },
        shimmer: {
          "0%": { backgroundPosition: "200% 0" },
          "100%": { backgroundPosition: "-200% 0" },
        },
      },
      animation: {
        "fade-up": "fade-up 0.4s ease-out both",
        "pop-in": "pop-in 0.3s ease-out both",
        "pulse-dot": "pulseDot 1.2s ease-in-out infinite",
        shimmer: "shimmer 2.5s linear infinite",
      },
    },
  },
  plugins: [],
};

export default config;

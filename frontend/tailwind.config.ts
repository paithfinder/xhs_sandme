import type { Config } from "tailwindcss";

export default {
  content: ["./index.html", "./src/**/*.{vue,ts}"],
  theme: {
    extend: {
      colors: {
        base: "var(--bg-base)",
        soft: "var(--bg-soft)",
        surface: "var(--surface)",
        "surface-alt": "var(--surface-alt)",
        primary: "var(--primary)",
        "primary-deep": "var(--primary-deep)",
        secondary: "var(--secondary)",
        accent: "var(--accent)",
        line: "var(--line)",
        text: {
          main: "var(--text-main)",
          sub: "var(--text-sub)",
        },
        success: "var(--success)",
        warning: "var(--warning)",
        danger: "var(--danger)",
      },
      fontFamily: {
        sans: ["Noto Sans SC", "PingFang SC", "Microsoft YaHei", "sans-serif"],
        display: ["Source Serif 4", "Noto Serif SC", "serif"],
      },
      borderRadius: {
        panel: "24px",
        card: "18px",
        btn: "14px",
      },
      boxShadow: {
        panel: "0 18px 40px rgba(31, 41, 55, 0.08)",
        card: "0 10px 24px rgba(31, 41, 55, 0.06)",
        hover: "0 20px 40px rgba(31, 41, 55, 0.10)",
      },
      maxWidth: {
        shell: "1440px",
      },
    },
  },
  plugins: [],
} satisfies Config;

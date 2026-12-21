import type { Config } from "tailwindcss";

const config: Config = {
  content: ["./app/**/*.{js,ts,jsx,tsx,mdx}", "./components/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        forest: {
          50: "#f2f8f3",
          600: "#2f6b45",
          700: "#265438",
        },
      },
    },
  },
  plugins: [],
};

export default config;

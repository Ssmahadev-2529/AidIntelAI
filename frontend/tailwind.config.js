/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Reddit Sans"', "system-ui", "-apple-system", "sans-serif"],
        mono: ['"JetBrains Mono"', "ui-monospace", "SFMono-Regular", "monospace"],
      },
      colors: {
        sage: {
          50: "#f3f6f2",
          100: "#e3eae2",
          200: "#c8d5c7",
          400: "#8fa68e",
          600: "#2f5e4e",
          700: "#254b3e",
        },
        charcoal: {
          950: "#161615",
          900: "#1c1c1c",
          850: "#222220",
          800: "#262626",
          700: "#343432",
        },
        stonebg: {
          50: "#faf9f6",
          100: "#f4f2ec",
          200: "#e6e3da",
          300: "#d4d0c5",
        },
      },
      borderRadius: {
        sharp: "6px",
      },
    },
  },
  plugins: [],
};

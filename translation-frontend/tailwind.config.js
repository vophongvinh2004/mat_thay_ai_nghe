/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        sand: "#F5F1ED",
        ink: "#2C2C2C",
        ivory: "#FFFFFF",
      },
      fontFamily: {
        display: ["'Be Vietnam Pro'", "sans-serif"],
        sans: ["'Inter'", "'Segoe UI'", "sans-serif"],
      },
      boxShadow: {
        soft: "0 24px 50px -25px rgba(0,0,0,0.18)",
        panel: "0 18px 40px -28px rgba(0,0,0,0.32)",
      },
    },
  },
  plugins: [],
}


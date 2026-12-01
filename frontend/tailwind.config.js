/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        studio: {
          950: '#0a0b0e',
          900: '#111318',
          850: '#161922',
          800: '#1c202c',
          700: '#282e3f',
          600: '#384157',
        },
        cyber: {
          purple: '#9333ea',
          violet: '#a855f7',
          neon: '#06b6d4',
          emerald: '#10b981',
          amber: '#f59e0b',
          rose: '#f43f5e',
        }
      },
      fontFamily: {
        gaming: ['Inter', 'system-ui', 'sans-serif'],
      }
    },
  },
  plugins: [],
}

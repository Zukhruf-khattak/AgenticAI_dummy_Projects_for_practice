/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        // Modern Indigo / Violet brand palette
        primary: {
          50:  '#eef2ff',
          100: '#e0e7ff',
          200: '#c7d2fe',
          300: '#a5b4fc',
          400: '#818cf8',
          500: '#6366f1',
          600: '#4f46e5',
          700: '#4338ca',
          800: '#3730a3',
          900: '#312e81',
          950: '#1e1b4b',
        },
        // Clean, crisp light surface scale
        surface: {
          50:  '#ffffff',   // Pure White
          100: '#f8fafc',   // Slate 50 — canvas background
          200: '#f1f5f9',   // Slate 100 — subtle panels, input bg
          300: '#e2e8f0',   // Slate 200 — standard border
          400: '#cbd5e1',   // Slate 300 — hover border
          500: '#94a3b8',   // Slate 400 — muted placeholder
          600: '#64748b',   // Slate 500 — secondary text
          700: '#475569',   // Slate 600 — body text
          800: '#1e293b',   // Slate 800 — titles, high emphasis
          900: '#0f172a',   // Slate 900 — headings, darkest slate
          950: '#020617',   // Deep slate
        },
        status: {
          queued:       '#64748b',
          planning:     '#4f46e5',
          researching:  '#059669',
          analyzing:    '#d97706',
          fact_checking:'#ea580c',
          writing:      '#2563eb',
          reviewing:    '#7c3aed',
          completed:    '#16a34a',
          failed:       '#dc2626',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      animation: {
        'fade-in':     'fadeIn 0.25s ease-in-out',
        'slide-up':    'slideUp 0.3s ease-out',
        'pulse-soft':  'pulseSoft 2s ease-in-out infinite',
        'spin-slow':   'spin 3s linear infinite',
      },
      keyframes: {
        fadeIn: {
          '0%':   { opacity: '0' },
          '100%': { opacity: '1' },
        },
        slideUp: {
          '0%':   { opacity: '0', transform: 'translateY(8px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        pulseSoft: {
          '0%, 100%': { opacity: '1' },
          '50%':      { opacity: '0.6' },
        },
      },
      borderRadius: {
        'xl': '0.75rem',
        '2xl': '1rem',
        '3xl': '1.5rem',
      },
      boxShadow: {
        '2xs': '0 1px 2px 0 rgba(0, 0, 0, 0.03)',
        'xs': '0 1px 2px 0 rgba(0, 0, 0, 0.05)',
        'card': '0 1px 3px 0 rgba(0, 0, 0, 0.05), 0 1px 2px -1px rgba(0, 0, 0, 0.05)',
        'card-hover': '0 10px 15px -3px rgba(0, 0, 0, 0.08), 0 4px 6px -4px rgba(0, 0, 0, 0.04)',
        'modal': '0 20px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1)',
      }
    },
  },
  plugins: [],
}

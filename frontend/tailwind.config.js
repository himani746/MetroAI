/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        // Brand palette
        forest:  { DEFAULT: '#5E6C5B', hover: '#4a5548', light: 'rgba(94,108,91,0.12)' },
        midnight: { DEFAULT: '#162A2C', soft: '#1e3638' },
        cream:   { DEFAULT: '#F4EFE6', dark: '#ede8df' },
        cloud:   { DEFAULT: '#FEFCF6' },
        storm:   { DEFAULT: '#686867' },
        sky:     { DEFAULT: '#D6E0E2' },
        // Semantic surface tokens
        surface: {
          base:     'var(--surface-base)',
          raised:   'var(--surface-raised)',
          overlay:  'var(--surface-overlay)',
          border:   'var(--surface-border)',
        },
        // Semantic text tokens
        ink: {
          primary:   'var(--ink-primary)',
          secondary: 'var(--ink-secondary)',
          muted:     'var(--ink-muted)',
        },
        // Brand interaction
        brand: {
          DEFAULT:  'var(--brand)',
          hover:    'var(--brand-hover)',
          subtle:   'var(--brand-subtle)',
        },
        // Status
        success: '#5E6C5B',
        warning: '#d97706',
        danger:  '#dc2626',
      },
      fontFamily: {
        sans:    ['DM Sans', 'system-ui', 'sans-serif'],
        display: ['"Syne"', 'sans-serif'],
        mono:    ['"JetBrains Mono"', 'monospace'],
      },
      fontSize: {
        '2xs': ['0.65rem', { lineHeight: '1rem' }],
      },
      borderRadius: {
        '2xl': '1rem',
        '3xl': '1.5rem',
      },
      boxShadow: {
        card:    '0 1px 3px 0 rgba(22,42,44,0.08), 0 1px 2px -1px rgba(22,42,44,0.06)',
        'card-md': '0 4px 12px 0 rgba(22,42,44,0.10)',
        glow:    '0 0 20px rgba(94,108,91,0.25)',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4,0,0.6,1) infinite',
        'fade-in':    'fadeIn 0.3s ease-out',
        'slide-up':   'slideUp 0.4s cubic-bezier(0.16,1,0.3,1)',
      },
      keyframes: {
        fadeIn:  { from: { opacity: '0' }, to: { opacity: '1' } },
        slideUp: { from: { opacity: '0', transform: 'translateY(12px)' }, to: { opacity: '1', transform: 'translateY(0)' } },
      },
      transitionTimingFunction: {
        spring: 'cubic-bezier(0.16, 1, 0.3, 1)',
      },
    },
  },
  plugins: [],
};

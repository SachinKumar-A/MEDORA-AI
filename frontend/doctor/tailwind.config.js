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
        primary: {
          DEFAULT: '#4F9CF9',
          hover: '#3B8EF3',
          light: '#EEF7FD',
        },
        secondary: {
          DEFAULT: '#6FB7FF',
          hover: '#5AA7F6',
          light: '#E8F4FF',
        },
        accent: {
          DEFAULT: '#8DD8FF',
          light: '#EAF6FF',
        },
        success: {
          DEFAULT: '#34C759',
          hover: '#2FA85A',
          light: '#DFF7E6',
        },
        warning: {
          DEFAULT: '#F5A623',
          hover: '#D98919',
          light: '#FFF2DA',
        },
        critical: {
          DEFAULT: '#EF4444',
          hover: '#D73737',
          light: '#FDE8E8',
        },
        info: {
          DEFAULT: '#3B82F6',
          hover: '#2569E1',
          light: '#E8F1FF',
        },
        dark: {
          bg: '#0B0F19',
          card: '#151D30',
          border: '#1F293D',
          text: '#F8FAFC',
          muted: '#94A3B8',
        },
        light: {
          bg: '#F8FBFD',
          card: '#FFFFFF',
          border: '#DCECF6',
          text: '#1F2937',
          muted: '#64748B',
        }
      },
      borderRadius: {
        'xl': '12px',
        '2xl': '16px',
        '3xl': '20px',
        '4xl': '24px',
      },
      boxShadow: {
        'premium': '0 4px 20px -2px rgba(15, 23, 42, 0.04), 0 2px 8px -1px rgba(15, 23, 42, 0.02)',
        'premium-hover': '0 12px 30px -4px rgba(15, 23, 42, 0.06), 0 4px 12px -2px rgba(15, 23, 42, 0.03)',
        'premium-dark': '0 4px 20px -2px rgba(0, 0, 0, 0.4), 0 2px 8px -1px rgba(0, 0, 0, 0.3)',
        'premium-dark-hover': '0 12px 30px -4px rgba(0, 0, 0, 0.5), 0 4px 12px -2px rgba(0, 0, 0, 0.4)',
        'glow-primary': '0 0 15px rgba(79, 156, 249, 0.24)',
        'glow-critical': '0 0 15px rgba(239, 68, 68, 0.25)',
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'shimmer': 'shimmer 2.5s infinite linear',
      },
      keyframes: {
        shimmer: {
          '0%': { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        }
      }
    },
  },
  plugins: [],
}

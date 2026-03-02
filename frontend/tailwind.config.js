/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,jsx}'],
  theme: {
    extend: {
      colors: {
        bg: '#05080c',
        surface: '#0a0f16',
        border: '#162030',
        accent: '#00e5ff',
        success: '#a8ff3e',
        warning: '#ffc947',
        danger: '#ff4757',
        text: '#c8d8e8',
        muted: '#4a6080'
      },
      fontFamily: {
        heading: ['"JetBrains Mono"', 'monospace'],
        body: ['"DM Sans"', 'system-ui', 'sans-serif'],
        code: ['"JetBrains Mono"', 'monospace']
      }
    }
  },
  plugins: []
}

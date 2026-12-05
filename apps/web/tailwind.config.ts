import type { Config } from 'tailwindcss';
import forms from '@tailwindcss/forms';
import trendpilotPreset from '@trendpilot/config/tailwind';

const config: Config = {
  presets: [trendpilotPreset],
  darkMode: 'class',
  content: [
    './src/app/**/*.{js,ts,jsx,tsx,mdx}',
    './src/components/**/*.{js,ts,jsx,tsx,mdx}',
    './src/features/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  plugins: [forms],
};

export default config;

import type { Metadata } from 'next';
import type { ReactNode } from 'react';
import { Inter, Source_Code_Pro } from 'next/font/google';
import './globals.css';

const inter = Inter({
  subsets: ['latin'],
  weight: ['400', '500', '600', '700'],
  variable: '--font-inter',
  display: 'swap',
});

const sourceCodePro = Source_Code_Pro({
  subsets: ['latin'],
  weight: ['400', '500', '600'],
  variable: '--font-source-code-pro',
  display: 'swap',
});

export const metadata: Metadata = {
  title: {
    default: 'TrendPilot AI — Trend Intelligence & Content Studio',
    template: '%s — TrendPilot AI',
  },
  description:
    'AI-powered Trend Intelligence and Content Automation platform with explicit human-in-the-loop approval.',
};

const THEME_INIT_SCRIPT = `
(function(){
  try {
    var t = localStorage.getItem('tp_theme');
    if (t === 'dark') document.documentElement.classList.add('dark');
  } catch (e) {}
})();
`;

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html
      lang="en"
      suppressHydrationWarning
      className={`${inter.variable} ${sourceCodePro.variable}`}
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_INIT_SCRIPT }} />
      </head>
      <body className="bg-light-surface text-light-on-surface dark:bg-dark-surface dark:text-dark-on-surface font-body antialiased">
        {children}
      </body>
    </html>
  );
}

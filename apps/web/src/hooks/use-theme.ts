'use client';

import { useEffect } from 'react';
import { useUiStore } from '@/stores/ui.store';

export function useTheme() {
  const theme = useUiStore((s) => s.theme);
  const setTheme = useUiStore((s) => s.setTheme);
  const toggleTheme = useUiStore((s) => s.toggleTheme);

  useEffect(() => {
    try {
      const saved = localStorage.getItem('tp_theme');
      if (saved === 'dark' || saved === 'light') {
        setTheme(saved);
      }
    } catch {
      // Ignore storage restrictions
    }
  }, [setTheme]);

  return { theme, setTheme, toggleTheme };
}

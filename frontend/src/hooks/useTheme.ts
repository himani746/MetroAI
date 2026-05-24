import { useEffect } from 'react';
import { useThemeStore, applyThemeToDOM } from '@/store/useThemeStore';

/** Syncs theme store → DOM class. Must be called once near the app root. */
export function useTheme() {
  const { theme, toggleTheme, setTheme } = useThemeStore();

  useEffect(() => {
    applyThemeToDOM(theme);
  }, [theme]);

  return { theme, toggleTheme, setTheme, isDark: theme === 'dark' };
}

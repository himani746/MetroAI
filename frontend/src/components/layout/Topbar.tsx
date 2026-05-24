import { Moon, Sun, LogIn, LogOut, Shield, Menu } from 'lucide-react';
import { motion } from 'framer-motion';
import { useTheme } from '@/hooks/useTheme';
import { useAuthStore } from '@/store/useAuthStore';
import { useTrainStore } from '@/store/useTrainStore';
import { Button } from '@/components/ui/Button';
import { cn } from '@/utils/cn';

interface TopbarProps {
  onLoginClick: () => void;
  onMobileMenuToggle: () => void;
}

export function Topbar({ onLoginClick, onMobileMenuToggle }: TopbarProps) {
  const { toggleTheme, isDark } = useTheme();
  const { isAuthenticated, role, clearAuth } = useAuthStore();
  const { wsConnected } = useTrainStore();

  return (
    <header className="fixed top-0 left-0 right-0 z-40 h-14 glass border-b border-surface-border">
      <div className="flex items-center justify-between h-full px-4 max-w-screen-xl mx-auto">
        {/* Logo */}
        <div className="flex items-center gap-3">
          <button
            onClick={onMobileMenuToggle}
            className="lg:hidden p-1.5 rounded-lg text-ink-secondary hover:text-ink-primary hover:bg-surface-raised transition-colors"
            aria-label="Toggle menu"
          >
            <Menu className="w-5 h-5" />
          </button>

          <div className="flex items-center gap-2.5">
            <div className="w-7 h-7 rounded-lg bg-brand flex items-center justify-center shadow-glow">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="white" strokeWidth="2.5">
                <rect x="4" y="4" width="16" height="16" rx="2" />
                <path d="M9 4v16M15 4v16M4 12h16" />
              </svg>
            </div>
            <span className="font-display font-bold text-sm text-ink-primary tracking-tight hidden sm:block">
              Kochi Metro <span className="text-brand">AI</span>
            </span>
          </div>
        </div>

        {/* Right actions */}
        <div className="flex items-center gap-2">
          {/* WS status indicator */}
          <div className="hidden sm:flex items-center gap-1.5 text-2xs font-mono text-ink-muted">
            <span className={cn(
              'w-1.5 h-1.5 rounded-full',
              wsConnected ? 'bg-forest animate-pulse-slow' : 'bg-ink-muted'
            )} />
            {wsConnected ? 'Live' : 'Polling'}
          </div>

          {/* Theme toggle */}
          <motion.button
            onClick={toggleTheme}
            className="p-2 rounded-xl text-ink-secondary hover:text-ink-primary hover:bg-surface-raised transition-colors"
            whileTap={{ scale: 0.9 }}
            aria-label={`Switch to ${isDark ? 'light' : 'dark'} mode`}
          >
            {isDark ? <Sun className="w-4 h-4" /> : <Moon className="w-4 h-4" />}
          </motion.button>

          {/* Auth button */}
          {isAuthenticated ? (
            <div className="flex items-center gap-2">
              <span className="hidden sm:flex items-center gap-1.5 text-2xs font-mono text-ink-muted px-2 py-1 bg-surface-raised rounded-lg border border-surface-border">
                <Shield className="w-3 h-3 text-brand" />
                {role}
              </span>
              <Button
                variant="ghost"
                size="xs"
                onClick={clearAuth}
                icon={<LogOut className="w-3.5 h-3.5" />}
              >
                <span className="hidden sm:inline">Sign out</span>
              </Button>
            </div>
          ) : (
            <Button
              variant="outline"
              size="xs"
              onClick={onLoginClick}
              icon={<LogIn className="w-3.5 h-3.5" />}
            >
              <span className="hidden sm:inline">Admin</span>
            </Button>
          )}
        </div>
      </div>
    </header>
  );
}

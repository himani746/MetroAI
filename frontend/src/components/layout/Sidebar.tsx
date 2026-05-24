import { NavLink, useLocation } from 'react-router-dom';
import { motion, AnimatePresence } from 'framer-motion';
import {
  LayoutDashboard,
  Brain,
  MapPin,
  Users,
  ShieldCheck,
  X,
} from 'lucide-react';
import { cn } from '@/utils/cn';
import { useAuthStore } from '@/store/useAuthStore';

interface NavItem {
  label: string;
  path: string;
  icon: React.ReactNode;
  adminOnly?: boolean;
}

const navItems: NavItem[] = [
  { label: 'Home',          path: '/',           icon: <MapPin className="w-4 h-4" /> },
  { label: 'Dashboard',     path: '/dashboard',  icon: <LayoutDashboard className="w-4 h-4" /> },
  { label: 'AI Insights',   path: '/analytics',  icon: <Brain className="w-4 h-4" /> },
  { label: 'Team',          path: '/team',       icon: <Users className="w-4 h-4" /> },
  { label: 'Admin',         path: '/admin',      icon: <ShieldCheck className="w-4 h-4" />, adminOnly: true },
];

interface SidebarProps {
  mobileOpen: boolean;
  onMobileClose: () => void;
}

export function Sidebar({ mobileOpen, onMobileClose }: SidebarProps) {
  const { role } = useAuthStore();
  const isAdmin = role === 'admin';

  const visibleItems = navItems.filter(item => !item.adminOnly || isAdmin);

  return (
    <>
      {/* Desktop sidebar */}
      <aside className="hidden lg:flex flex-col fixed left-0 top-14 bottom-0 w-52 border-r border-surface-border bg-surface-raised z-30 py-4">
        <SidebarContent items={visibleItems} onClose={() => {}} />
      </aside>

      {/* Mobile sidebar overlay */}
      <AnimatePresence>
        {mobileOpen && (
          <>
            <motion.div
              className="lg:hidden fixed inset-0 z-40 bg-midnight/50 backdrop-blur-sm"
              initial={{ opacity: 0 }}
              animate={{ opacity: 1 }}
              exit={{ opacity: 0 }}
              onClick={onMobileClose}
            />
            <motion.aside
              className="lg:hidden fixed left-0 top-0 bottom-0 w-64 z-50 bg-surface-raised border-r border-surface-border py-4 pt-16"
              initial={{ x: -260 }}
              animate={{ x: 0 }}
              exit={{ x: -260 }}
              transition={{ type: 'spring', damping: 25, stiffness: 300 }}
            >
              <button
                onClick={onMobileClose}
                className="absolute top-4 right-4 text-ink-muted hover:text-ink-primary p-1"
              >
                <X className="w-5 h-5" />
              </button>
              <SidebarContent items={visibleItems} onClose={onMobileClose} />
            </motion.aside>
          </>
        )}
      </AnimatePresence>
    </>
  );
}

function SidebarContent({
  items,
  onClose,
}: {
  items: NavItem[];
  onClose: () => void;
}) {
  const location = useLocation();

  return (
    <nav className="flex flex-col gap-1 px-3 flex-1">
      {/* Section label */}
      <p className="data-label px-2 mb-2">Navigation</p>

      {items.map((item) => {
        const isActive = location.pathname === item.path;
        return (
          <NavLink
            key={item.path}
            to={item.path}
            onClick={onClose}
            className={cn(
              'flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium',
              'transition-all duration-150',
              isActive
                ? 'bg-brand/10 text-brand font-semibold'
                : 'text-ink-secondary hover:text-ink-primary hover:bg-surface-base'
            )}
          >
            <span className={cn(isActive ? 'text-brand' : 'text-ink-muted')}>
              {item.icon}
            </span>
            {item.label}
            {isActive && (
              <motion.span
                layoutId="sidebar-indicator"
                className="ml-auto w-1.5 h-1.5 rounded-full bg-brand"
              />
            )}
          </NavLink>
        );
      })}

      {/* Bottom branding */}
      <div className="mt-auto pt-4 border-t border-surface-border px-2">
        <p className="text-2xs font-mono text-ink-muted leading-relaxed">
          Blue Line Operations<br />
          Aluva ↔ Tripunithura<br />
          25 Stations
        </p>
      </div>
    </nav>
  );
}

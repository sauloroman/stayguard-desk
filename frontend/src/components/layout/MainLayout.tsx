import { BedDouble, Menu, X } from 'lucide-react';
import { useEffect, useState, type ReactNode } from 'react';
import { NavLink } from 'react-router-dom';
import { useAnalyticsStore } from '../../hooks/useAnalyticsStore';

interface MainLayoutProps {
  children: ReactNode;
}

const NAV_ITEMS = [
  { to: '/reservations', label: 'Recepción' },
  { to: '/policy-simulator', label: 'Simulador y Casos' },
  { to: '/model-audit', label: 'Auditoría del Modelo' },
] as const;

export const MainLayout = ({ children }: MainLayoutProps) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const { health, startLoadingHealth } = useAnalyticsStore();

  useEffect(() => {
    void startLoadingHealth();
  }, [startLoadingHealth]);

  const isHealthy = health?.status === 'ok' && health?.databaseConnected;

  return (
    <div className="min-h-screen bg-ivory text-stone-900 flex flex-col">
      <header className="sticky top-0 z-30 border-b border-stone-200 bg-white/95 backdrop-blur-xs">
        <div className="mx-auto flex h-16 max-w-7xl items-center justify-between px-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-8">
            <NavLink to="/reservations" className="flex items-center gap-2.5">
              <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-forest-900 text-white">
                <BedDouble className="h-4.5 w-4.5" />
              </div>
              <div className="leading-tight">
                <span className="block text-sm font-bold tracking-tight text-stone-900">
                  StayGuard Desk
                </span>
                <span className="block text-[11px] font-medium text-stone-500">
                  Gestión de Reservas
                </span>
              </div>
            </NavLink>

            <nav className="hidden md:flex items-center gap-1">
              {NAV_ITEMS.map(({ to, label }) => (
                <NavLink
                  key={to}
                  to={to}
                  className={({ isActive }) =>
                    `rounded-lg px-3.5 py-2 text-sm font-medium transition-colors ${
                      isActive
                        ? 'bg-forest-50 text-forest-900 font-semibold'
                        : 'text-stone-600 hover:bg-stone-100 hover:text-stone-900'
                    }`
                  }
                >
                  {label}
                </NavLink>
              ))}
            </nav>
          </div>

          <div className="flex items-center gap-3">
            <div className="hidden sm:flex items-center gap-2 rounded-full border border-stone-200 bg-ivory px-3 py-1.5 text-xs text-stone-600">
              <span
                className={`h-2 w-2 rounded-full ${
                  isHealthy ? 'bg-forest-700' : 'bg-amber-500'
                }`}
              />
              <span>
                {isHealthy ? 'Recepción en línea · Atlas' : 'Verificando conexión...'}
              </span>
            </div>

            <button
              type="button"
              onClick={() => setMobileMenuOpen((prev) => !prev)}
              className="rounded-lg border border-stone-200 p-2 text-stone-700 hover:bg-stone-100 md:hidden"
              aria-label="Menú"
            >
              {mobileMenuOpen ? <X className="h-4 w-4" /> : <Menu className="h-4 w-4" />}
            </button>
          </div>
        </div>

        {mobileMenuOpen && (
          <div className="border-t border-stone-200 bg-white px-4 py-3 md:hidden">
            <nav className="flex flex-col gap-1">
              {NAV_ITEMS.map(({ to, label }) => (
                <NavLink
                  key={to}
                  to={to}
                  onClick={() => setMobileMenuOpen(false)}
                  className={({ isActive }) =>
                    `rounded-lg px-3 py-2 text-sm font-medium ${
                      isActive
                        ? 'bg-forest-50 text-forest-900 font-semibold'
                        : 'text-stone-600 hover:bg-stone-100'
                    }`
                  }
                >
                  {label}
                </NavLink>
              ))}
            </nav>
          </div>
        )}
      </header>

      <main className="flex-1">
        <div className="mx-auto max-w-7xl px-4 py-6 sm:px-6 lg:px-8 lg:py-8">
          {children}
        </div>
      </main>
    </div>
  );
};

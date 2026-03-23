import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  Trophy,
  Calendar,
  Users,
  X,
  ChevronLeft,
  Activity,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useUiStore } from "@/stores";

const navigation = [
  { name: "Dashboard", href: "/", icon: LayoutDashboard },
  { name: "Ligler", href: "/leagues", icon: Trophy },
  { name: "Maclar", href: "/matches", icon: Calendar },
  { name: "Takimlar", href: "/teams", icon: Users },
] as const;

function Sidebar() {
  const { sidebarOpen, setSidebarOpen, sidebarCollapsed, toggleSidebarCollapsed } =
    useUiStore();

  return (
    <>
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-40 bg-black/50 backdrop-blur-sm lg:hidden"
          onClick={() => setSidebarOpen(false)}
          aria-hidden="true"
        />
      )}

      {/* Sidebar */}
      <aside
        className={cn(
          "fixed inset-y-0 left-0 z-50 flex flex-col border-r border-surface-200 bg-white",
          "transition-all duration-300 ease-in-out",
          sidebarOpen ? "translate-x-0" : "-translate-x-full",
          "lg:translate-x-0 lg:static",
          sidebarCollapsed ? "lg:w-[72px]" : "lg:w-64",
          "w-64",
        )}
      >
        {/* Logo area */}
        <div className="flex h-16 items-center justify-between border-b border-surface-200 px-4">
          <div className={cn("flex items-center gap-2.5", sidebarCollapsed && "lg:justify-center")}>
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-brand-600 text-white">
              <Activity className="h-5 w-5" />
            </div>
            {!sidebarCollapsed && (
              <div className="flex flex-col">
                <span className="text-sm font-bold text-surface-900">Sport Analysis</span>
                <span className="text-xs text-surface-500">Futbol Analiz</span>
              </div>
            )}
          </div>

          {/* Mobile close button */}
          <button
            onClick={() => setSidebarOpen(false)}
            className="rounded-lg p-1.5 text-surface-400 hover:bg-surface-100 hover:text-surface-600 lg:hidden"
            aria-label="Menuyu kapat"
          >
            <X className="h-5 w-5" />
          </button>

          {/* Desktop collapse button */}
          <button
            onClick={toggleSidebarCollapsed}
            className={cn(
              "hidden rounded-lg p-1.5 text-surface-400 hover:bg-surface-100 hover:text-surface-600 lg:flex",
              sidebarCollapsed && "lg:hidden",
            )}
            aria-label="Menuyu daralt"
          >
            <ChevronLeft className="h-5 w-5" />
          </button>
        </div>

        {/* Navigation */}
        <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
          {navigation.map((item) => (
            <NavLink
              key={item.href}
              to={item.href}
              end={item.href === "/"}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                cn(
                  "group flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium",
                  "transition-all duration-200",
                  isActive
                    ? "bg-brand-50 text-brand-700"
                    : "text-surface-600 hover:bg-surface-50 hover:text-surface-900",
                  sidebarCollapsed && "lg:justify-center lg:px-2",
                )
              }
            >
              <item.icon
                className={cn(
                  "h-5 w-5 shrink-0",
                  "transition-colors duration-200",
                )}
              />
              {!sidebarCollapsed && <span>{item.name}</span>}
            </NavLink>
          ))}
        </nav>

        {/* Expand button when collapsed */}
        {sidebarCollapsed && (
          <div className="hidden border-t border-surface-200 p-3 lg:block">
            <button
              onClick={toggleSidebarCollapsed}
              className="flex w-full items-center justify-center rounded-lg p-2 text-surface-400 hover:bg-surface-100 hover:text-surface-600"
              aria-label="Menuyu genislet"
            >
              <ChevronLeft className="h-5 w-5 rotate-180" />
            </button>
          </div>
        )}
      </aside>
    </>
  );
}

export { Sidebar };

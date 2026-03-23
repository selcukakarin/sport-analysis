import { Menu, Search } from "lucide-react";
import { useUiStore } from "@/stores";
import { useLocation } from "react-router-dom";

const pageTitles: Record<string, string> = {
  "/": "Dashboard",
  "/leagues": "Ligler",
  "/matches": "Maclar",
  "/teams": "Takimlar",
};

function Header() {
  const { toggleSidebar } = useUiStore();
  const location = useLocation();

  const getPageTitle = () => {
    // Check exact match first
    if (pageTitles[location.pathname]) {
      return pageTitles[location.pathname];
    }
    // Check prefix matches
    for (const [path, title] of Object.entries(pageTitles)) {
      if (path !== "/" && location.pathname.startsWith(path)) {
        return title;
      }
    }
    return "Sport Analysis";
  };

  return (
    <header className="sticky top-0 z-30 flex h-16 items-center gap-4 border-b border-surface-200 bg-white/80 px-4 backdrop-blur-md sm:px-6">
      {/* Mobile menu button */}
      <button
        onClick={toggleSidebar}
        className="rounded-lg p-2 text-surface-500 hover:bg-surface-100 hover:text-surface-700 lg:hidden"
        aria-label="Menuyu ac"
      >
        <Menu className="h-5 w-5" />
      </button>

      {/* Page title */}
      <h1 className="text-lg font-semibold text-surface-900">{getPageTitle()}</h1>

      {/* Spacer */}
      <div className="flex-1" />

      {/* Search (placeholder) */}
      <div className="hidden items-center gap-2 rounded-lg border border-surface-200 bg-surface-50 px-3 py-2 text-sm text-surface-400 sm:flex">
        <Search className="h-4 w-4" />
        <span>Ara...</span>
        <kbd className="ml-4 rounded border border-surface-200 bg-white px-1.5 py-0.5 text-xs font-mono text-surface-400">
          Ctrl+K
        </kbd>
      </div>
    </header>
  );
}

export { Header };

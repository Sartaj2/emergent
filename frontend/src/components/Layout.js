import { Outlet } from "react-router-dom";
import { Moon, Sun, Calendar } from "lucide-react";
import { useTheme } from "@/components/ThemeProvider";
import { Button } from "@/components/ui/button";
import { Link, useLocation } from "react-router-dom";

export default function Layout() {
  const { theme, setTheme } = useTheme();
  const location = useLocation();

  return (
    <div className="min-h-screen bg-gradient-to-b from-background to-slate-50 dark:to-slate-950">
      {/* Header */}
      <header className="sticky top-0 z-50 w-full border-b border-border/60 bg-background/80 backdrop-blur-md supports-[backdrop-filter]:bg-background/60">
        <div className="container mx-auto flex h-16 items-center justify-between px-6">
          <Link to="/" className="flex items-center gap-3 group" data-testid="logo-link">
            <div className="flex h-10 w-10 items-center justify-center rounded-xl bg-accent/10 text-accent transition-all group-hover:bg-accent group-hover:text-white">
              <Calendar className="h-5 w-5" />
            </div>
            <div>
              <h1 className="text-xl font-bold tracking-tight">The Daily Focus</h1>
              <p className="text-xs font-mono text-muted-foreground uppercase tracking-wider">Current Affairs</p>
            </div>
          </Link>

          <div className="flex items-center gap-4">
            <Link
              to="/"
              className={`text-sm font-medium transition-colors hover:text-accent ${location.pathname === '/' ? 'text-accent' : 'text-muted-foreground'}`}
              data-testid="nav-home"
            >
              Browse
            </Link>
            <Link
              to="/admin"
              className={`text-sm font-medium transition-colors hover:text-accent ${location.pathname === '/admin' ? 'text-accent' : 'text-muted-foreground'}`}
              data-testid="nav-admin"
            >
              Admin
            </Link>
            <Button
              variant="ghost"
              size="icon"
              onClick={() => setTheme(theme === "light" ? "dark" : "light")}
              className="rounded-full"
              data-testid="theme-toggle"
            >
              {theme === "light" ? <Moon className="h-5 w-5" /> : <Sun className="h-5 w-5" />}
            </Button>
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="container mx-auto">
        <Outlet />
      </main>

      {/* Footer */}
      <footer className="mt-16 border-t border-border/60 py-8">
        <div className="container mx-auto px-6 text-center text-sm text-muted-foreground">
          <p>© 2025 The Daily Focus. Designed for competitive exam aspirants.</p>
        </div>
      </footer>
    </div>
  );
}
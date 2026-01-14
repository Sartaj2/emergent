import { Outlet } from "react-router-dom";
import { Moon, Sun, Calendar, Crown, User, LogIn } from "lucide-react";
import { useTheme } from "@/components/ThemeProvider";
import { useAuth } from "@/contexts/AuthContext";
import { Button } from "@/components/ui/button";
import { Link, useLocation } from "react-router-dom";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import { Badge } from "@/components/ui/badge";

export default function Layout() {
  const { theme, setTheme } = useTheme();
  const { user, subscription, logout, isAuthenticated } = useAuth();
  const location = useLocation();

  const isPremium = subscription?.is_premium;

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

            {!isPremium && isAuthenticated && (
              <Link to="/premium">
                <Button
                  size="sm"
                  className="h-8 px-4 rounded-full bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600"
                  data-testid="nav-premium"
                >
                  <Crown className="h-3 w-3 mr-1" />
                  Upgrade
                </Button>
              </Link>
            )}

            <Button
              variant="ghost"
              size="icon"
              onClick={() => setTheme(theme === "light" ? "dark" : "light")}
              className="rounded-full"
              data-testid="theme-toggle"
            >
              {theme === "light" ? <Moon className="h-5 w-5" /> : <Sun className="h-5 w-5" />}
            </Button>

            {isAuthenticated ? (
              <DropdownMenu>
                <DropdownMenuTrigger asChild>
                  <Button variant="ghost" size="icon" className="rounded-full" data-testid="user-menu">
                    {user.picture ? (
                      <img src={user.picture} alt={user.name} className="h-8 w-8 rounded-full" />
                    ) : (
                      <User className="h-5 w-5" />
                    )}
                  </Button>
                </DropdownMenuTrigger>
                <DropdownMenuContent align="end" className="w-56">
                  <div className="px-2 py-2">
                    <p className="text-sm font-medium">{user.name}</p>
                    <p className="text-xs text-muted-foreground">{user.email}</p>
                    {isPremium && (
                      <Badge className="mt-2 bg-accent text-white">
                        <Crown className="h-3 w-3 mr-1" />
                        Premium
                      </Badge>
                    )}
                  </div>
                  <DropdownMenuSeparator />
                  <DropdownMenuItem asChild>
                    <Link to="/profile" className="cursor-pointer">
                      Profile Settings
                    </Link>
                  </DropdownMenuItem>
                  {!isPremium && (
                    <DropdownMenuItem asChild>
                      <Link to="/premium" className="cursor-pointer text-accent">
                        <Crown className="h-4 w-4 mr-2" />
                        Upgrade to Premium
                      </Link>
                    </DropdownMenuItem>
                  )}
                  <DropdownMenuSeparator />
                  <DropdownMenuItem onClick={logout} className="cursor-pointer">
                    Logout
                  </DropdownMenuItem>
                </DropdownMenuContent>
              </DropdownMenu>
            ) : (
              <Link to="/login">
                <Button size="sm" className="h-8 px-4 rounded-full" data-testid="nav-login">
                  <LogIn className="h-3 w-3 mr-1" />
                  Sign In
                </Button>
              </Link>
            )}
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
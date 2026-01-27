import { useAuth } from "@/contexts/AuthContext";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { User, LogOut } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { toast } from "sonner";

export default function ProfilePage() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    toast.success("Logged out successfully");
    navigate("/login");
  };

  if (!user) {
    navigate("/login");
    return null;
  }

  return (
    <div className="py-4 sm:py-8 px-4 sm:px-6 max-w-3xl mx-auto">
      <h1 className="text-2xl sm:text-3xl font-bold tracking-tight mb-6 sm:mb-8">
        Profile Settings
      </h1>

      {/* User Info Card */}
      <Card className="p-4 sm:p-6 mb-4 sm:mb-6">
        <div className="flex items-start gap-3 sm:gap-4">
          <div className="flex h-12 w-12 sm:h-16 sm:w-16 items-center justify-center rounded-full bg-accent/10 flex-shrink-0">
            {user.picture ? (
              <img
                src={user.picture}
                alt={user.name}
                className="h-12 w-12 sm:h-16 sm:w-16 rounded-full"
              />
            ) : (
              <User className="h-6 w-6 sm:h-8 sm:w-8 text-accent" />
            )}
          </div>
          <div className="flex-1 min-w-0">
            <h2 className="text-lg sm:text-xl font-semibold mb-1 truncate">
              {user.name}
            </h2>
            <p className="text-xs sm:text-sm text-muted-foreground mb-2 sm:mb-3 truncate">
              {user.email}
            </p>
          </div>
        </div>
      </Card>

      {/* Logout */}
      <Button
        onClick={handleLogout}
        variant="outline"
        className="w-full text-sm"
        data-testid="logout-button"
      >
        <LogOut className="h-4 w-4 mr-2" />
        Logout
      </Button>
    </div>
  );
}

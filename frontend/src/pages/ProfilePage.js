import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { User, Crown, LogOut, Calendar } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import axios from 'axios';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function ProfilePage() {
  const { user, subscription, logout, refreshSubscription } = useAuth();
  const navigate = useNavigate();

  const handleLogout = async () => {
    await logout();
    toast.success('Logged out successfully');
    navigate('/login');
  };

  const handleCancelSubscription = async () => {
    if (!window.confirm('Are you sure you want to cancel your premium subscription?')) {
      return;
    }

    try {
      await axios.post(`${API}/subscription/cancel`, {}, { withCredentials: true });
      toast.success('Subscription cancelled');
      await refreshSubscription();
    } catch (error) {
      toast.error('Failed to cancel subscription');
    }
  };

  if (!user) {
    navigate('/login');
    return null;
  }

  const isPremium = subscription?.is_premium;

  return (
    <div className="py-4 sm:py-8 px-4 sm:px-6 max-w-3xl mx-auto">
      <h1 className="text-2xl sm:text-3xl font-bold tracking-tight mb-6 sm:mb-8">Profile Settings</h1>

      {/* User Info Card */}
      <Card className="p-4 sm:p-6 mb-4 sm:mb-6">
        <div className="flex items-start gap-3 sm:gap-4">
          <div className="flex h-12 w-12 sm:h-16 sm:w-16 items-center justify-center rounded-full bg-accent/10 flex-shrink-0">
            {user.picture ? (
              <img src={user.picture} alt={user.name} className="h-12 w-12 sm:h-16 sm:w-16 rounded-full" />
            ) : (
              <User className="h-6 w-6 sm:h-8 sm:w-8 text-accent" />
            )}
          </div>
          <div className="flex-1 min-w-0">
            <h2 className="text-lg sm:text-xl font-semibold mb-1 truncate">{user.name}</h2>
            <p className="text-xs sm:text-sm text-muted-foreground mb-2 sm:mb-3 truncate">{user.email}</p>
            {isPremium && (
              <Badge className="bg-accent text-white text-xs">
                <Crown className="h-3 w-3 mr-1" />
                Premium Member
              </Badge>
            )}
          </div>
        </div>
      </Card>

      {/* Subscription Card */}
      <Card className="p-4 sm:p-6 mb-4 sm:mb-6">
        <h3 className="text-base sm:text-lg font-semibold mb-3 sm:mb-4 flex items-center gap-2">
          <Calendar className="h-4 w-4 sm:h-5 sm:w-5" />
          Subscription
        </h3>

        {isPremium ? (
          <div>
            <div className="space-y-2 mb-4">
              <div className="flex justify-between text-xs sm:text-sm">
                <span className="text-muted-foreground">Plan Type:</span>
                <span className="font-medium capitalize">{subscription.plan_type}</span>
              </div>
              <div className="flex justify-between text-xs sm:text-sm">
                <span className="text-muted-foreground">Days Remaining:</span>
                <span className="font-medium">{subscription.days_remaining} days</span>
              </div>
              <div className="flex justify-between text-xs sm:text-sm">
                <span className="text-muted-foreground">Expires On:</span>
                <span className="font-medium">
                  {new Date(subscription.subscription_end).toLocaleDateString()}
                </span>
              </div>
            </div>
            <Button
              variant="outline"
              onClick={handleCancelSubscription}
              className="w-full text-sm"
              data-testid="cancel-subscription"
            >
              Cancel Subscription
            </Button>
          </div>
        ) : (
          <div>
            <p className="text-xs sm:text-sm text-muted-foreground mb-4">
              You're currently on the free plan. Upgrade to Premium for unlimited access!
            </p>
            <Button
              onClick={() => navigate('/premium')}
              className="w-full text-sm"
              data-testid="upgrade-button"
            >
              <Crown className="h-4 w-4 mr-2" />
              Upgrade to Premium
            </Button>
          </div>
        )}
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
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
    <div className="py-8 px-6 max-w-3xl mx-auto">
      <h1 className="text-3xl font-bold tracking-tight mb-8">Profile Settings</h1>

      {/* User Info Card */}
      <Card className="p-6 mb-6">
        <div className="flex items-start gap-4">
          <div className="flex h-16 w-16 items-center justify-center rounded-full bg-accent/10">
            {user.picture ? (
              <img src={user.picture} alt={user.name} className="h-16 w-16 rounded-full" />
            ) : (
              <User className="h-8 w-8 text-accent" />
            )}
          </div>
          <div className="flex-1">
            <h2 className="text-xl font-semibold mb-1">{user.name}</h2>
            <p className="text-sm text-muted-foreground mb-3">{user.email}</p>
            {isPremium && (
              <Badge className="bg-accent text-white">
                <Crown className="h-3 w-3 mr-1" />
                Premium Member
              </Badge>
            )}
          </div>
        </div>
      </Card>

      {/* Subscription Card */}
      <Card className="p-6 mb-6">
        <h3 className="text-lg font-semibold mb-4 flex items-center gap-2">
          <Calendar className="h-5 w-5" />
          Subscription
        </h3>

        {isPremium ? (
          <div>
            <div className="space-y-2 mb-4">
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Plan Type:</span>
                <span className="font-medium capitalize">{subscription.plan_type}</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Days Remaining:</span>
                <span className="font-medium">{subscription.days_remaining} days</span>
              </div>
              <div className="flex justify-between text-sm">
                <span className="text-muted-foreground">Expires On:</span>
                <span className="font-medium">
                  {new Date(subscription.subscription_end).toLocaleDateString()}
                </span>
              </div>
            </div>
            <Button
              variant="outline"
              onClick={handleCancelSubscription}
              className="w-full"
              data-testid="cancel-subscription"
            >
              Cancel Subscription
            </Button>
          </div>
        ) : (
          <div>
            <p className="text-sm text-muted-foreground mb-4">
              You're currently on the free plan. Upgrade to Premium for unlimited access!
            </p>
            <Button
              onClick={() => navigate('/premium')}
              className="w-full"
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
        className="w-full"
        data-testid="logout-button"
      >
        <LogOut className="h-4 w-4 mr-2" />
        Logout
      </Button>
    </div>
  );
}
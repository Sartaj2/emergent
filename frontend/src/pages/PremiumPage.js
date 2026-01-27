import { useState, useEffect } from 'react';
import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/button';
import { Card } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { Check, Crown, Sparkles } from 'lucide-react';
import axios from 'axios';
import { toast } from 'sonner';
import { useNavigate } from 'react-router-dom';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function PremiumPage() {
  const [pricing, setPricing] = useState(null);
  const [loading, setLoading] = useState(true);
  const [activating, setActivating] = useState(null);
  const { user, subscription, refreshSubscription, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  useEffect(() => {
    fetchPricing();
  }, []);

  const fetchPricing = async () => {
    try {
      const response = await axios.get(`${API}/subscription/pricing`);
      setPricing(response.data);
    } catch (error) {
      console.error('Error fetching pricing:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleUpgrade = async (planType) => {
    if (!isAuthenticated) {
      toast.error('Please sign in to upgrade');
      navigate('/login');
      return;
    }

    setActivating(planType);
    try {
      const response = await axios.post(
        `${API}/subscription/activate`,
        { plan_type: planType, payment_token: 'MOCK_TOKEN_' + Date.now() },
        { withCredentials: true }
      );
      
      toast.success('Premium activated successfully! 🎉');
      await refreshSubscription();
      setTimeout(() => navigate('/'), 1500);
    } catch (error) {
      toast.error(error.response?.data?.detail || 'Activation failed');
    } finally {
      setActivating(null);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-accent border-r-transparent mb-4"></div>
          <p className="text-lg text-muted-foreground">Loading pricing...</p>
        </div>
      </div>
    );
  }

  const isPremium = subscription?.is_premium;

  return (
    <div className="py-6 sm:py-12 px-4 sm:px-6">
      {/* Hero Section */}
      <div className="text-center mb-8 sm:mb-12 max-w-3xl mx-auto">
        <div className="inline-flex items-center gap-2 bg-accent/10 text-accent px-3 sm:px-4 py-1.5 sm:py-2 rounded-full mb-3 sm:mb-4 text-sm">
          <Crown className="h-3.5 w-3.5 sm:h-4 sm:w-4" />
          <span className="text-xs sm:text-sm font-medium">Premium Membership</span>
        </div>
        
        <h1 className="text-3xl sm:text-4xl md:text-5xl font-bold tracking-tight leading-tight mb-3 sm:mb-4">
          Unlock Your Exam Success
        </h1>
        <p className="text-sm sm:text-lg text-muted-foreground px-4">
          Get unlimited access to all current affairs, remove ads, and access premium features designed for serious aspirants.
        </p>
      </div>

      {isPremium && (
        <div className="max-w-2xl mx-auto mb-6 sm:mb-8 px-4">
          <Card className="p-4 sm:p-6 bg-gradient-to-r from-accent/10 to-accent/5 border-accent/20">
            <div className="flex items-center gap-3">
              <div className="flex h-10 w-10 sm:h-12 sm:w-12 items-center justify-center rounded-full bg-accent text-white flex-shrink-0">
                <Sparkles className="h-5 w-5 sm:h-6 sm:w-6" />
              </div>
              <div className="flex-1 min-w-0">
                <h3 className="font-semibold text-sm sm:text-base">You're Premium!</h3>
                <p className="text-xs sm:text-sm text-muted-foreground truncate">
                  {subscription.days_remaining} days remaining • {subscription.plan_type} plan
                </p>
              </div>
            </div>
          </Card>
        </div>
      )}

      {/* Pricing Cards */}
      <div className="max-w-5xl mx-auto grid grid-cols-1 md:grid-cols-2 gap-4 sm:gap-8 mb-8 sm:mb-12 px-4">
        {pricing?.plans.map((plan) => {
          const isPopular = plan.type === 'yearly';
          return (
            <Card
              key={plan.type}
              className={`relative p-6 sm:p-8 ${isPopular ? 'border-accent border-2 shadow-lg' : ''}`}
              data-testid={`plan-${plan.type}`}
            >
              {isPopular && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2">
                  <Badge className="bg-accent text-white px-3 sm:px-4 py-1 text-xs">Most Popular</Badge>
                </div>
              )}

              <div className="mb-4 sm:mb-6">
                <h3 className="text-xl sm:text-2xl font-bold capitalize mb-2">{plan.type} Plan</h3>
                <div className="flex items-baseline gap-2">
                  <span className="text-3xl sm:text-4xl font-bold">₹{plan.price}</span>
                  <span className="text-sm sm:text-base text-muted-foreground">/{plan.duration}</span>
                </div>
                {plan.savings && (
                  <p className="text-xs sm:text-sm text-green-600 dark:text-green-400 font-medium mt-1">
                    {plan.savings}
                  </p>
                )}
              </div>

              <ul className="space-y-2 sm:space-y-3 mb-6 sm:mb-8">
                {plan.features.map((feature, index) => (
                  <li key={index} className="flex items-start gap-2 sm:gap-3">
                    <Check className="h-4 w-4 sm:h-5 sm:w-5 text-accent flex-shrink-0 mt-0.5" />
                    <span className="text-xs sm:text-sm">{feature}</span>
                  </li>
                ))}
              </ul>

              <Button
                onClick={() => handleUpgrade(plan.type)}
                className="w-full h-10 sm:h-11 rounded-full text-sm"
                variant={isPopular ? 'default' : 'outline'}
                disabled={isPremium || activating === plan.type}
                data-testid={`upgrade-${plan.type}`}
              >
                {activating === plan.type
                  ? 'Processing...'
                  : isPremium
                  ? 'Current Plan'
                  : 'Upgrade Now'}
              </Button>
            </Card>
          );
        })}
      </div>

      {/* Features Highlight */}
      <div className="max-w-4xl mx-auto px-4">
        <h2 className="text-xl sm:text-2xl font-bold text-center mb-6 sm:mb-8">Why Go Premium?</h2>
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 sm:gap-6">
          <Card className="p-4 sm:p-6">
            <h3 className="font-semibold mb-2 text-sm sm:text-base">Ad-Free Experience</h3>
            <p className="text-xs sm:text-sm text-muted-foreground">
              Focus on your studies without any distractions. No ads, just pure learning.
            </p>
          </Card>
          <Card className="p-4 sm:p-6">
            <h3 className="font-semibold mb-2 text-sm sm:text-base">Complete Access</h3>
            <p className="text-xs sm:text-sm text-muted-foreground">
              Access all current affairs from any month and year. Perfect for comprehensive revision.
            </p>
          </Card>
          <Card className="p-4 sm:p-6">
            <h3 className="font-semibold mb-2 text-sm sm:text-base">Smart Features</h3>
            <p className="text-xs sm:text-sm text-muted-foreground">
              Bookmark important affairs, download PDFs, and get priority support.
            </p>
          </Card>
        </div>
      </div>

      {/* Money-back guarantee note */}
      <p className="text-center text-xs sm:text-sm text-muted-foreground mt-6 sm:mt-8 px-4">
        * All plans include a 7-day satisfaction guarantee. Cancel anytime.
      </p>
    </div>
  );
}
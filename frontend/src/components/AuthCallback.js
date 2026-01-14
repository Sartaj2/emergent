import { useEffect, useRef } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '@/contexts/AuthContext';
import { toast } from 'sonner';
import axios from 'axios';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function AuthCallback() {
  const navigate = useNavigate();
  const location = useLocation();
  const { checkAuth } = useAuth();
  const hasProcessed = useRef(false);

  useEffect(() => {
    // Prevent double processing in React StrictMode
    if (hasProcessed.current) return;
    hasProcessed.current = true;

    const processSession = async () => {
      try {
        console.log('Processing OAuth callback...');
        console.log('Location:', location.search, location.hash);
        
        // Extract session_id from URL fragment or query
        let sessionId = null;
        
        // Try hash first
        if (location.hash) {
          const hash = location.hash.substring(1);
          const params = new URLSearchParams(hash);
          sessionId = params.get('session_id');
        }
        
        // Try query params if not in hash
        if (!sessionId && location.search) {
          const params = new URLSearchParams(location.search);
          sessionId = params.get('session_id');
        }

        console.log('Session ID:', sessionId);

        if (!sessionId) {
          console.error('No session_id found');
          toast.error('Invalid authentication session');
          navigate('/login');
          return;
        }

        // Exchange session_id for user data
        console.log('Exchanging session_id for user data...');
        const response = await axios.get(`${API}/auth/session?session_id=${sessionId}`, {
          withCredentials: true
        });

        console.log('Auth response:', response.data);
        
        // Refresh auth context
        await checkAuth();

        // Navigate to home
        navigate('/', { replace: true });
        
        toast.success(`Welcome, ${response.data.user.name}! 🎉`);
      } catch (error) {
        console.error('Auth callback error:', error);
        console.error('Error details:', error.response?.data);
        toast.error(error.response?.data?.detail || 'Authentication failed');
        navigate('/login');
      }
    };

    processSession();
  }, [location, navigate, checkAuth]);

  return (
    <div className="flex items-center justify-center min-h-screen">
      <div className="text-center">
        <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-accent border-r-transparent mb-4"></div>
        <p className="text-lg text-muted-foreground">Completing sign-in...</p>
        <p className="text-sm text-muted-foreground mt-2">Please wait...</p>
      </div>
    </div>
  );
}
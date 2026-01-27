import { useState, useEffect } from "react";
import axios from "axios";
import { AffairCard } from "@/components/AffairCard";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Filter, X, Lock, Crown } from "lucide-react";
import { toast } from "sonner";
import { useAuth } from "@/contexts/AuthContext";
import { Link } from "react-router-dom";
import { Card } from "@/components/ui/card";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function HomePage() {
  const [affairs, setAffairs] = useState([]);
  const [categories, setCategories] = useState([]);
  const [regions, setRegions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [initializing, setInitializing] = useState(false);
  const [autoUpdateStatus, setAutoUpdateStatus] = useState(null);
  const { isAuthenticated, isPremium: isPremiumUser } = useAuth();

  // Filters
  const [selectedMonth, setSelectedMonth] = useState("");
  const [selectedYear, setSelectedYear] = useState("");
  const [selectedRegion, setSelectedRegion] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("");
  const [selectedImportance, setSelectedImportance] = useState("");

  const months = [
    { value: "1", label: "January" },
    { value: "2", label: "February" },
    { value: "3", label: "March" },
    { value: "4", label: "April" },
    { value: "5", label: "May" },
    { value: "6", label: "June" },
    { value: "7", label: "July" },
    { value: "8", label: "August" },
    { value: "9", label: "September" },
    { value: "10", label: "October" },
    { value: "11", label: "November" },
    { value: "12", label: "December" },
  ];

  const years = ["2024", "2025", "2026"];
  const importanceLevels = ["High", "Medium", "Low"];

  useEffect(() => {
    fetchInitialData();
    fetchAutoUpdateStatus();
  }, []);

  useEffect(() => {
    fetchAffairs();
  }, [selectedMonth, selectedYear, selectedRegion, selectedCategory, selectedImportance]);

  const fetchInitialData = async () => {
    try {
      const [categoriesRes, regionsRes] = await Promise.all([
        axios.get(`${API}/categories`),
        axios.get(`${API}/regions`),
      ]);

      setCategories(categoriesRes.data);
      setRegions(regionsRes.data);

      // Check if we need to initialize data
      const affairsRes = await axios.get(`${API}/current-affairs?limit=1`);
      if (affairsRes.data.length === 0) {
        setInitializing(true);
        await axios.post(`${API}/initialize-data`);
        // Also seed comprehensive data
        await axios.post(`${API}/seed-comprehensive-data`);
        toast.success("Sample data initialized successfully");
        setInitializing(false);
      }
    } catch (error) {
      console.error("Error fetching initial data:", error);
      toast.error("Failed to load initial data");
    }
  };

  const loadComprehensiveData = async () => {
    setInitializing(true);
    try {
      const response = await axios.post(`${API}/seed-comprehensive-data`);
      toast.success(response.data.message + ` (${response.data.new_affairs_added} new affairs added)`);
      await fetchAffairs();
    } catch (error) {
      console.error("Error loading comprehensive data:", error);
      toast.error("Failed to load comprehensive data");
    } finally {
      setInitializing(false);
    }
  };

  const fetchAutoUpdateStatus = async () => {
    try {
      const response = await axios.get(`${API}/auto-update/status`);
      setAutoUpdateStatus(response.data);
    } catch (error) {
      console.error("Error fetching auto-update status:", error);
    }
  };

  const triggerManualUpdate = async () => {
    setInitializing(true);
    try {
      const response = await axios.post(`${API}/auto-update/trigger`);
      if (response.data.status === "success") {
        toast.success(response.data.message);
        await fetchAffairs();
      } else {
        toast.error(response.data.message);
      }
    } catch (error) {
      console.error("Error triggering auto-update:", error);
      toast.error("Failed to fetch latest affairs");
    } finally {
      setInitializing(false);
    }
  };

  const toggleAutoUpdate = async (enable) => {
    try {
      const endpoint = enable ? "start" : "stop";
      const response = await axios.post(`${API}/auto-update/${endpoint}`);
      toast.success(response.data.message);
      await fetchAutoUpdateStatus();
    } catch (error) {
      console.error("Error toggling auto-update:", error);
      toast.error("Failed to toggle auto-update");
    }
  };

  const fetchAffairs = async () => {
    setLoading(true);
    try {
      const params = new URLSearchParams();
      if (selectedMonth) params.append("month", selectedMonth);
      if (selectedYear) params.append("year", selectedYear);
      if (selectedRegion) params.append("region_name", selectedRegion);
      if (selectedCategory) params.append("category", selectedCategory);
      if (selectedImportance) params.append("importance", selectedImportance);

      const response = await axios.get(`${API}/current-affairs?${params.toString()}`, {
        withCredentials: true
      });
      setAffairs(response.data);
    } catch (error) {
      console.error("Error fetching affairs:", error);
      toast.error("Failed to load current affairs");
    } finally {
      setLoading(false);
    }
  };

  const clearFilters = () => {
    setSelectedMonth("");
    setSelectedYear("");
    setSelectedRegion("");
    setSelectedCategory("");
    setSelectedImportance("");
  };

  const hasActiveFilters = selectedMonth || selectedRegion || selectedCategory || selectedImportance;

  if (initializing) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-accent border-r-transparent mb-4"></div>
          <p className="text-lg text-muted-foreground">Initializing sample data...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="py-4 sm:py-8 px-4 sm:px-6">
      {/* Hero Section */}
      <div className="mb-6 sm:mb-8">
        <div className="flex flex-col sm:flex-row sm:items-end sm:justify-between gap-4 mb-4 sm:mb-6">
          <div>
            <h1 className="text-2xl sm:text-4xl md:text-5xl font-bold tracking-tight leading-tight mb-2 sm:mb-3" data-testid="page-title">
              Current Affairs
            </h1>
            <p className="text-sm sm:text-lg leading-relaxed text-slate-600 dark:text-slate-300 max-w-2xl" data-testid="page-subtitle">
              Stay updated with exam-focused current affairs for RAS, UPSC, and State PSCs.
            </p>
          </div>
          <div className="flex flex-col sm:flex-row gap-2 sm:gap-3">
            <Button
              onClick={triggerManualUpdate}
              variant="default"
              className="h-10 px-4 sm:px-6 rounded-full text-sm"
              disabled={initializing}
              data-testid="fetch-latest"
            >
              {initializing ? "Fetching..." : "Fetch Latest"}
            </Button>
            <Button
              onClick={loadComprehensiveData}
              variant="outline"
              className="h-10 px-4 sm:px-6 rounded-full text-sm"
              disabled={initializing}
              data-testid="load-more-data"
            >
              Load More Data
            </Button>
          </div>
        </div>

        {/* Auto-update status banner */}
        {autoUpdateStatus && (
          <div className="bg-accent/10 border border-accent/20 rounded-lg p-4 mb-4" data-testid="auto-update-status">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
              <div className="flex items-center gap-3">
                <div className={`flex h-2 w-2 rounded-full flex-shrink-0 ${autoUpdateStatus.status === 'active' ? 'bg-green-500 animate-pulse' : 'bg-gray-400'}`}></div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium">
                    Auto-Update {autoUpdateStatus.status === 'active' ? 'Active' : 'Stopped'}
                  </p>
                  <p className="text-xs text-muted-foreground truncate">
                    {autoUpdateStatus.next_run} • {autoUpdateStatus.description}
                  </p>
                </div>
              </div>
              <div className="flex items-center justify-between sm:justify-end gap-3">
                <span className="text-xs text-muted-foreground">{autoUpdateStatus.cost}</span>
                <Button
                  onClick={() => toggleAutoUpdate(autoUpdateStatus.status !== 'active')}
                  variant={autoUpdateStatus.status === 'active' ? 'destructive' : 'default'}
                  size="sm"
                  className="h-8 px-3 sm:px-4 rounded-full text-xs"
                  data-testid="toggle-auto-update"
                >
                  {autoUpdateStatus.status === 'active' ? 'Stop' : 'Start'}
                </Button>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Free User Content Restriction Warning */}
      {isAuthenticated && !isPremiumUser && (
        <Card className="mb-4 sm:mb-6 p-4 sm:p-6 bg-gradient-to-r from-amber-50 to-orange-50 dark:from-amber-950/20 dark:to-orange-950/20 border-amber-200 dark:border-amber-800">
          <div className="flex flex-col sm:flex-row items-start gap-3 sm:gap-4">
            <div className="flex h-10 w-10 sm:h-12 sm:w-12 items-center justify-center rounded-full bg-amber-100 dark:bg-amber-900/30 text-amber-600 dark:text-amber-400 flex-shrink-0">
              <Lock className="h-5 w-5 sm:h-6 sm:w-6" />
            </div>
            <div className="flex-1">
              <h3 className="font-semibold text-amber-900 dark:text-amber-100 mb-1 text-sm sm:text-base">
                Limited Access - Last 2 Months Only
              </h3>
              <p className="text-xs sm:text-sm text-amber-800 dark:text-amber-200 mb-3">
                Free users can access current affairs from the last 2 months. Upgrade to Premium to unlock all historical data.
              </p>
              <Link to="/premium">
                <Button size="sm" className="h-8 sm:h-9 text-xs sm:text-sm rounded-full bg-gradient-to-r from-amber-500 to-orange-500 hover:from-amber-600 hover:to-orange-600 w-full sm:w-auto">
                  <Crown className="h-3 w-3 sm:h-4 sm:w-4 mr-1 sm:mr-2" />
                  Unlock All - ₹49/month
                </Button>
              </Link>
            </div>
          </div>
        </Card>
      )}

      {/* Filters */}
      <div className="mb-6 sm:mb-8 p-4 sm:p-6 bg-card border border-border/60 rounded-xl" data-testid="filters-section">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center gap-2">
            <Filter className="h-4 w-4 sm:h-5 sm:w-5 text-accent" />
            <h2 className="text-base sm:text-lg font-semibold">Filters</h2>
          </div>
          {hasActiveFilters && (
            <Button
              variant="ghost"
              size="sm"
              onClick={clearFilters}
              className="text-xs sm:text-sm h-8"
              data-testid="clear-filters"
            >
              <X className="h-3 w-3 sm:h-4 sm:w-4 mr-1" />
              Clear
            </Button>
          )}
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3 sm:gap-4">
          <div>
            <label className="text-xs sm:text-sm font-medium mb-2 block">Month</label>
            <Select value={selectedMonth} onValueChange={setSelectedMonth}>
              <SelectTrigger data-testid="month-filter" className="h-10">
                <SelectValue placeholder="All Months" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="__all__">All Months</SelectItem>
                {months.map((month) => (
                  <SelectItem key={month.value} value={month.value}>
                    {month.label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div>
            <label className="text-xs sm:text-sm font-medium mb-2 block">Year</label>
            <Select value={selectedYear} onValueChange={setSelectedYear}>
              <SelectTrigger data-testid="year-filter" className="h-10">
                <SelectValue placeholder="All Years" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="__all__">All Years</SelectItem>
                {years.map((year) => (
                  <SelectItem key={year} value={year}>
                    {year}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div>
            <label className="text-xs sm:text-sm font-medium mb-2 block">Region</label>
            <Select value={selectedRegion} onValueChange={setSelectedRegion}>
              <SelectTrigger data-testid="region-filter" className="h-10">
                <SelectValue placeholder="All Regions" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="__all__">All Regions</SelectItem>
                {regions.map((region) => (
                  <SelectItem key={region.id} value={region.name}>
                    {region.name} ({region.type})
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div>
            <label className="text-xs sm:text-sm font-medium mb-2 block">Category</label>
            <Select value={selectedCategory} onValueChange={setSelectedCategory}>
              <SelectTrigger data-testid="category-filter" className="h-10">
                <SelectValue placeholder="All Categories" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="__all__">All Categories</SelectItem>
                {categories.map((category) => (
                  <SelectItem key={category.id} value={category.name}>
                    {category.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>

          <div>
            <label className="text-xs sm:text-sm font-medium mb-2 block">Importance</label>
            <Select value={selectedImportance} onValueChange={setSelectedImportance}>
              <SelectTrigger data-testid="importance-filter" className="h-10">
                <SelectValue placeholder="All Levels" />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="__all__">All Levels</SelectItem>
                {importanceLevels.map((level) => (
                  <SelectItem key={level} value={level}>
                    {level}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
        </div>
      </div>

      {/* Results */}
      {loading ? (
        <div className="flex items-center justify-center min-h-[40vh]">
          <div className="text-center">
            <div className="inline-block h-10 w-10 animate-spin rounded-full border-4 border-solid border-accent border-r-transparent mb-4"></div>
            <p className="text-muted-foreground text-sm">Loading...</p>
          </div>
        </div>
      ) : affairs.length === 0 ? (
        <div className="text-center py-12 sm:py-16" data-testid="no-results">
          <p className="text-lg sm:text-xl text-muted-foreground mb-2">No current affairs found</p>
          <p className="text-xs sm:text-sm text-muted-foreground">Try adjusting your filters</p>
        </div>
      ) : (
        <div>
          <div className="mb-3 sm:mb-4">
            <p className="text-xs sm:text-sm text-muted-foreground" data-testid="results-count">
              Showing {affairs.length} result{affairs.length !== 1 ? 's' : ''}
            </p>
          </div>
          <div className="grid grid-cols-1 lg:grid-cols-2 xl:grid-cols-3 gap-4 sm:gap-6" data-testid="affairs-grid">
            {affairs.map((affair) => (
              <AffairCard key={affair.id} affair={affair} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
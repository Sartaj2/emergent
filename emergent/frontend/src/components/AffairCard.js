import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Clock, MapPin, ArrowRight, Bookmark } from "lucide-react";
import { Link } from "react-router-dom";
import { useAuth } from "@/contexts/AuthContext";
import { useState } from "react";
import axios from "axios";
import { toast } from "sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export const ImportanceTag = ({ importance }) => {
  const configs = {
    High: {
      className:
        "bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300 border-red-200 dark:border-red-800",
    },
    Medium: {
      className:
        "bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800",
    },
    Low: {
      className:
        "bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800",
    },
  };

  return (
    <Badge
      variant="outline"
      className={`font-mono text-xs uppercase tracking-wider ${configs[importance]?.className || ""}`}
      data-testid={`importance-${importance.toLowerCase()}`}
    >
      {importance}
    </Badge>
  );
};

export const AffairCard = ({
  affair,
  isBookmarked: initialBookmarked = false,
  onBookmarkChange,
}) => {
  const [isBookmarked, setIsBookmarked] = useState(initialBookmarked);
  const [bookmarking, setBookmarking] = useState(false);
  const { isAuthenticated } = useAuth();

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US", {
      month: "short",
      day: "numeric",
      year: "numeric",
    });
  };

  const handleBookmark = async (e) => {
    e.preventDefault();
    e.stopPropagation();

    if (!isAuthenticated) {
      toast.error("Please sign in to bookmark");
      return;
    }

    setBookmarking(true);
    try {
      if (isBookmarked) {
        await axios.delete(`${API}/bookmarks/${affair.id}`, {
          withCredentials: true,
        });
        setIsBookmarked(false);
        toast.success("Bookmark removed");
      } else {
        await axios.post(
          `${API}/bookmarks/${affair.id}`,
          {},
          { withCredentials: true },
        );
        setIsBookmarked(true);
        toast.success("Bookmarked!");
      }
      if (onBookmarkChange) onBookmarkChange();
    } catch (error) {
      toast.error(error.response?.data?.detail || "Bookmark action failed");
    } finally {
      setBookmarking(false);
    }
  };

  return (
    <div
      className="affair-card h-full bg-card border border-border/60 rounded-xl overflow-hidden hover:shadow-lg p-4 sm:p-6 flex flex-col relative"
      data-testid={`affair-card-${affair.id}`}
    >
      {/* Bookmark button */}
      {isAuthenticated && (
        <button
          onClick={handleBookmark}
          disabled={bookmarking}
          className={`absolute top-3 right-3 sm:top-4 sm:right-4 p-1.5 sm:p-2 rounded-full transition-all ${
            isBookmarked
              ? "bg-accent text-white"
              : "bg-muted hover:bg-accent/10 text-muted-foreground hover:text-accent"
          }`}
          data-testid={`bookmark-${affair.id}`}
        >
          <Bookmark
            className={`h-3.5 w-3.5 sm:h-4 sm:w-4 ${isBookmarked ? "fill-current" : ""}`}
          />
        </button>
      )}

      <div className="flex items-start justify-between gap-2 sm:gap-3 mb-2 sm:mb-3 pr-8">
        <ImportanceTag importance={affair.importance} />
        <Badge
          variant="secondary"
          className="text-xs font-medium"
          data-testid="category-badge"
        >
          {affair.category_name}
        </Badge>
      </div>

      <h3
        className="text-base sm:text-xl font-bold tracking-tight mb-2 sm:mb-3 line-clamp-2 pr-6 sm:pr-8"
        data-testid="affair-title"
      >
        {affair.title}
      </h3>

      <p
        className="text-sm sm:text-base leading-relaxed text-slate-600 dark:text-slate-300 mb-3 sm:mb-4 line-clamp-3 flex-grow"
        data-testid="affair-description"
      >
        {affair.short_description}
      </p>

      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3 sm:gap-4 text-xs sm:text-sm">
        <div className="flex flex-wrap items-center gap-3 sm:gap-4 text-muted-foreground">
          <div className="flex items-center gap-1.5">
            <Clock className="h-3.5 w-3.5 sm:h-4 sm:w-4 flex-shrink-0" />
            <span className="font-mono" data-testid="affair-date">
              {formatDate(affair.date)}
            </span>
          </div>
          <div className="flex items-center gap-1.5">
            <MapPin className="h-3.5 w-3.5 sm:h-4 sm:w-4 flex-shrink-0" />
            <span data-testid="affair-region">{affair.region_name}</span>
          </div>
        </div>

        <Link to={`/affair/${affair.id}`} className="sm:ml-auto">
          <Button
            variant="ghost"
            size="sm"
            className="group hover:bg-accent hover:text-accent-foreground h-8 px-3 text-xs w-full sm:w-auto"
            data-testid={`view-details-${affair.id}`}
          >
            View Details
            <ArrowRight className="h-3 w-3 sm:h-4 sm:w-4 ml-1 transition-transform group-hover:translate-x-1" />
          </Button>
        </Link>
      </div>
    </div>
  );
};

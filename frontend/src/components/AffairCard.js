import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Clock, MapPin, ArrowRight } from "lucide-react";
import { Link } from "react-router-dom";

export const ImportanceTag = ({ importance }) => {
  const configs = {
    High: {
      className: "bg-red-100 dark:bg-red-900/30 text-red-700 dark:text-red-300 border-red-200 dark:border-red-800"
    },
    Medium: {
      className: "bg-amber-100 dark:bg-amber-900/30 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800"
    },
    Low: {
      className: "bg-blue-100 dark:bg-blue-900/30 text-blue-700 dark:text-blue-300 border-blue-200 dark:border-blue-800"
    }
  };

  return (
    <Badge
      variant="outline"
      className={`font-mono text-xs uppercase tracking-wider ${configs[importance]?.className || ''}`}
      data-testid={`importance-${importance.toLowerCase()}`}
    >
      {importance}
    </Badge>
  );
};

export const AffairCard = ({ affair }) => {
  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  };

  return (
    <div className="affair-card h-full bg-card border border-border/60 rounded-xl overflow-hidden hover:shadow-lg p-6 flex flex-col" data-testid={`affair-card-${affair.id}`}>
      <div className="flex items-start justify-between gap-3 mb-3">
        <ImportanceTag importance={affair.importance} />
        <Badge variant="secondary" className="text-xs font-medium" data-testid="category-badge">
          {affair.category_name}
        </Badge>
      </div>

      <h3 className="text-xl font-bold tracking-tight mb-3 line-clamp-2" data-testid="affair-title">
        {affair.title}
      </h3>

      <p className="text-base leading-relaxed text-slate-600 dark:text-slate-300 mb-4 line-clamp-3 flex-grow" data-testid="affair-description">
        {affair.short_description}
      </p>

      <div className="flex items-center justify-between gap-4 text-sm">
        <div className="flex items-center gap-4 text-muted-foreground">
          <div className="flex items-center gap-1.5">
            <Clock className="h-4 w-4" />
            <span className="font-mono" data-testid="affair-date">{formatDate(affair.date)}</span>
          </div>
          <div className="flex items-center gap-1.5">
            <MapPin className="h-4 w-4" />
            <span data-testid="affair-region">{affair.region_name}</span>
          </div>
        </div>
        
        <Link to={`/affair/${affair.id}`}>
          <Button 
            variant="ghost" 
            size="sm" 
            className="group hover:bg-accent hover:text-accent-foreground"
            data-testid={`view-details-${affair.id}`}
          >
            View Details
            <ArrowRight className="h-4 w-4 ml-1 transition-transform group-hover:translate-x-1" />
          </Button>
        </Link>
      </div>
    </div>
  );
};
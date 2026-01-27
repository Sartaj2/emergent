import { useState, useEffect } from "react";
import { useParams, Link } from "react-router-dom";
import axios from "axios";
import { ImportanceTag } from "@/components/AffairCard";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { ArrowLeft, Calendar, MapPin, ExternalLink } from "lucide-react";
import { toast } from "sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

export default function DetailPage() {
  const { id } = useParams();
  const [affair, setAffair] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchAffair();
  }, [id, fetchAffair]);

  const fetchAffair = async () => {
    try {
      const response = await axios.get(`${API}/current-affairs/${id}`);
      setAffair(response.data);
    } catch (error) {
      console.error("Error fetching affair:", error);
      toast.error("Failed to load current affair details");
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateStr) => {
    const date = new Date(dateStr);
    return date.toLocaleDateString("en-US", {
      weekday: "long",
      year: "numeric",
      month: "long",
      day: "numeric",
    });
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center min-h-[60vh]">
        <div className="text-center">
          <div className="inline-block h-12 w-12 animate-spin rounded-full border-4 border-solid border-accent border-r-transparent mb-4"></div>
          <p className="text-lg text-muted-foreground">Loading...</p>
        </div>
      </div>
    );
  }

  if (!affair) {
    return (
      <div className="py-12 px-6 text-center">
        <h2 className="text-2xl font-bold mb-4">Current Affair Not Found</h2>
        <Link to="/">
          <Button data-testid="back-home">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Home
          </Button>
        </Link>
      </div>
    );
  }

  return (
    <div className="py-8">
      <div className="max-w-3xl mx-auto px-6">
        {/* Back Button */}
        <Link to="/" className="inline-block mb-6">
          <Button variant="ghost" size="sm" data-testid="back-button">
            <ArrowLeft className="h-4 w-4 mr-2" />
            Back to Browse
          </Button>
        </Link>

        {/* Main Content */}
        <article className="bg-card border border-border/60 rounded-xl overflow-hidden">
          {/* Header */}
          <div className="p-8 border-b border-border/60">
            <div className="flex items-start gap-3 mb-4">
              <ImportanceTag importance={affair.importance} />
              <Badge
                variant="secondary"
                className="text-xs font-medium"
                data-testid="detail-category"
              >
                {affair.category_name}
              </Badge>
            </div>

            <h1
              className="text-3xl md:text-4xl font-bold tracking-tight leading-tight mb-4"
              data-testid="detail-title"
            >
              {affair.title}
            </h1>

            <div className="flex flex-wrap items-center gap-4 text-sm text-muted-foreground">
              <div className="flex items-center gap-2">
                <Calendar className="h-4 w-4" />
                <span className="font-mono" data-testid="detail-date">
                  {formatDate(affair.date)}
                </span>
              </div>
              <div className="flex items-center gap-2">
                <MapPin className="h-4 w-4" />
                <span data-testid="detail-region">
                  {affair.region_name} ({affair.region_type})
                </span>
              </div>
            </div>
          </div>

          {/* Body */}
          <div className="p-8">
            <div className="prose prose-slate dark:prose-invert max-w-none">
              <p
                className="text-lg leading-loose"
                data-testid="detail-description"
              >
                {affair.short_description}
              </p>
            </div>

            {affair.source && (
              <div className="mt-8 pt-6 border-t border-border/60">
                <div className="flex items-center gap-2 text-sm text-muted-foreground">
                  <ExternalLink className="h-4 w-4" />
                  <span>Source:</span>
                  <span
                    className="font-medium text-foreground"
                    data-testid="detail-source"
                  >
                    {affair.source}
                  </span>
                </div>
              </div>
            )}
          </div>
        </article>

        {/* Metadata Card */}
        <div className="mt-6 p-6 bg-muted/50 rounded-xl">
          <h3 className="text-sm font-mono uppercase tracking-wider text-muted-foreground mb-3">
            Exam Focus
          </h3>
          <p className="text-sm leading-relaxed">
            This current affair is categorized as{" "}
            <strong>{affair.importance}</strong> importance for competitive
            exams. It falls under <strong>{affair.category_name}</strong> and is
            relevant for{" "}
            {affair.region_type === "state" ? "State PSC" : "National level"}{" "}
            examinations.
          </p>
        </div>
      </div>
    </div>
  );
}

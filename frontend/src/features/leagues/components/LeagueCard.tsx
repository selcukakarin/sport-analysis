import { useNavigate } from "react-router-dom";
import { Trophy, ChevronRight } from "lucide-react";
import { Badge } from "@/components/ui";
import { cn } from "@/lib/utils";
import type { LeagueSummary } from "@/types";

interface LeagueCardProps {
  league: LeagueSummary;
}

function LeagueCard({ league }: LeagueCardProps) {
  const navigate = useNavigate();

  return (
    <button
      onClick={() => navigate(`/leagues/${league.id}`)}
      className={cn(
        "flex w-full items-center gap-4 rounded-xl border border-surface-200 bg-white p-4",
        "text-left transition-all duration-200",
        "hover:shadow-card-hover hover:border-brand-200",
        "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-500",
      )}
    >
      <div className="flex h-11 w-11 shrink-0 items-center justify-center rounded-lg bg-brand-50 text-brand-600">
        <Trophy className="h-5 w-5" />
      </div>

      <div className="min-w-0 flex-1">
        <p className="truncate font-semibold text-surface-900">{league.name}</p>
        <p className="text-sm text-surface-500">{league.country_name}</p>
      </div>

      <div className="flex items-center gap-2">
        <Badge variant={league.is_active ? "success" : "default"} size="sm">
          {league.is_active ? "Aktif" : "Pasif"}
        </Badge>
        <Badge variant="outline" size="sm">
          Tier {league.tier}
        </Badge>
        <ChevronRight className="h-4 w-4 text-surface-400" />
      </div>
    </button>
  );
}

export { LeagueCard };

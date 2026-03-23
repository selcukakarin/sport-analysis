import { useParams, useNavigate } from "react-router-dom";
import { ArrowLeft } from "lucide-react";
import { useDocumentTitle } from "@/hooks";
import { LoadingSpinner } from "@/components/common";
import { Button, Card, Badge } from "@/components/ui";
import { formatDate, getMatchResult } from "@/lib/utils";
import { MatchDetailStats } from "../components/MatchDetailStats";
import { MatchDetailOdds } from "../components/MatchDetailOdds";
import { useMatch } from "../hooks/useMatches";

function MatchDetailPage() {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const matchId = Number(id);

  const { data, isLoading, isError, error } = useMatch(matchId);
  const match = data?.data;

  useDocumentTitle(
    match
      ? `${match.home_team.name} vs ${match.away_team.name}`
      : "Mac Detayi",
  );

  if (isLoading) {
    return <LoadingSpinner size="lg" text="Mac detaylari yukleniyor..." />;
  }

  if (isError || !match) {
    return (
      <div className="space-y-4">
        <Button
          variant="ghost"
          size="sm"
          leftIcon={<ArrowLeft className="h-4 w-4" />}
          onClick={() => navigate("/matches")}
        >
          Maclara Don
        </Button>
        <div className="rounded-lg border border-danger-500/20 bg-danger-500/5 p-6 text-center text-sm text-danger-600">
          {error?.message || "Mac bulunamadi."}
        </div>
      </div>
    );
  }

  const result = getMatchResult(match.full_time_home_goals, match.full_time_away_goals);

  return (
    <div className="space-y-6">
      {/* Back button */}
      <Button
        variant="ghost"
        size="sm"
        leftIcon={<ArrowLeft className="h-4 w-4" />}
        onClick={() => navigate("/matches")}
      >
        Maclara Don
      </Button>

      {/* Scoreboard */}
      <Card className="overflow-hidden">
        <div className="bg-gradient-to-r from-brand-600 to-brand-700 px-6 py-3">
          <div className="flex items-center justify-between text-sm text-white/80">
            <span>{match.league.name}</span>
            <span>{match.season.name}</span>
          </div>
        </div>

        <div className="px-6 py-8">
          <div className="flex items-center justify-center gap-6 sm:gap-12">
            {/* Home team */}
            <div className="flex-1 text-center">
              <p className="text-lg font-bold text-surface-900 sm:text-xl">
                {match.home_team.name}
              </p>
              <p className="mt-1 text-sm text-surface-500">{match.home_team.country_name}</p>
            </div>

            {/* Score */}
            <div className="flex flex-col items-center">
              <div className="flex items-center gap-3">
                <span className="text-4xl font-black tabular-nums text-surface-900 sm:text-5xl">
                  {match.full_time_home_goals ?? "-"}
                </span>
                <span className="text-2xl font-light text-surface-300 sm:text-3xl">:</span>
                <span className="text-4xl font-black tabular-nums text-surface-900 sm:text-5xl">
                  {match.full_time_away_goals ?? "-"}
                </span>
              </div>
              {match.half_time_home_goals !== null && match.half_time_away_goals !== null && (
                <p className="mt-2 text-sm text-surface-400">
                  IY: {match.half_time_home_goals} - {match.half_time_away_goals}
                </p>
              )}
              <p className="mt-1 text-sm text-surface-500">{formatDate(match.date)}</p>
              {result && (
                <Badge
                  variant={result === "H" ? "success" : result === "A" ? "danger" : "warning"}
                  className="mt-2"
                >
                  {result === "H"
                    ? "Ev Sahibi Kazandi"
                    : result === "A"
                      ? "Deplasman Kazandi"
                      : "Berabere"}
                </Badge>
              )}
            </div>

            {/* Away team */}
            <div className="flex-1 text-center">
              <p className="text-lg font-bold text-surface-900 sm:text-xl">
                {match.away_team.name}
              </p>
              <p className="mt-1 text-sm text-surface-500">{match.away_team.country_name}</p>
            </div>
          </div>
        </div>
      </Card>

      {/* Statistics */}
      {match.statistics && (
        <MatchDetailStats
          statistics={match.statistics}
          homeTeamName={match.home_team.name}
          awayTeamName={match.away_team.name}
        />
      )}

      {/* Odds */}
      {match.odds.length > 0 && (
        <div className="space-y-4">
          <h2 className="text-xl font-bold text-surface-900">Bahis Oranlari</h2>
          <MatchDetailOdds odds={match.odds} aggregates={match.market_aggregates} />
        </div>
      )}
    </div>
  );
}

export default MatchDetailPage;

import { useNavigate } from "react-router-dom";
import { Card, CardHeader, CardTitle, Badge } from "@/components/ui";
import { DataTable, type Column } from "@/components/common";
import { LoadingSpinner } from "@/components/common";
import { formatDateShort, getMatchResult } from "@/lib/utils";
import type { MatchSummary } from "@/types";

interface RecentMatchesTableProps {
  matches: MatchSummary[];
  isLoading: boolean;
}

function RecentMatchesTable({ matches, isLoading }: RecentMatchesTableProps) {
  const navigate = useNavigate();

  const columns: Column<MatchSummary>[] = [
    {
      key: "date",
      header: "Tarih",
      render: (match) => (
        <span className="text-surface-500">{formatDateShort(match.date)}</span>
      ),
    },
    {
      key: "league",
      header: "Lig",
      render: (match) => (
        <span className="font-medium text-surface-700">{match.league_name}</span>
      ),
    },
    {
      key: "home",
      header: "Ev Sahibi",
      render: (match) => (
        <span className="font-medium">{match.home_team_name}</span>
      ),
    },
    {
      key: "score",
      header: "Skor",
      render: (match) => {
        if (match.full_time_home_goals === null || match.full_time_away_goals === null) {
          return <span className="text-surface-400">-</span>;
        }
        return (
          <span className="font-bold tabular-nums">
            {match.full_time_home_goals} - {match.full_time_away_goals}
          </span>
        );
      },
      className: "text-center",
      headerClassName: "text-center",
    },
    {
      key: "away",
      header: "Deplasman",
      render: (match) => (
        <span className="font-medium">{match.away_team_name}</span>
      ),
    },
    {
      key: "result",
      header: "Sonuc",
      render: (match) => {
        const result = getMatchResult(match.full_time_home_goals, match.full_time_away_goals);
        if (!result) return <span className="text-surface-400">-</span>;
        return (
          <Badge
            variant={
              result === "H" ? "success" : result === "A" ? "danger" : "warning"
            }
            size="sm"
          >
            {result === "H" ? "Ev" : result === "A" ? "Dep" : "Ber"}
          </Badge>
        );
      },
      className: "text-center",
      headerClassName: "text-center",
    },
  ];

  return (
    <Card padding="none">
      <CardHeader className="px-4 pt-4 sm:px-6 sm:pt-6">
        <CardTitle>Son Maclar</CardTitle>
      </CardHeader>
      {isLoading ? (
        <LoadingSpinner size="md" text="Maclar yukleniyor..." />
      ) : (
        <DataTable
          columns={columns}
          data={matches}
          keyExtractor={(match) => match.id}
          onRowClick={(match) => navigate(`/matches/${match.id}`)}
        />
      )}
    </Card>
  );
}

export { RecentMatchesTable };

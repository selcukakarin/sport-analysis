import { Card, CardHeader, CardTitle } from "@/components/ui";
import type { MatchStatistics } from "@/types";

interface MatchDetailStatsProps {
  statistics: MatchStatistics;
  homeTeamName: string;
  awayTeamName: string;
}

interface StatRow {
  label: string;
  home: number | null;
  away: number | null;
}

function StatBar({ home, away }: { home: number; away: number }) {
  const total = home + away || 1;
  const homePercent = Math.round((home / total) * 100);
  const awayPercent = 100 - homePercent;

  return (
    <div className="flex h-2 w-full overflow-hidden rounded-full bg-surface-100">
      <div
        className="bg-brand-500 transition-all duration-500"
        style={{ width: `${homePercent}%` }}
      />
      <div
        className="bg-danger-400 transition-all duration-500"
        style={{ width: `${awayPercent}%` }}
      />
    </div>
  );
}

function MatchDetailStats({ statistics, homeTeamName, awayTeamName }: MatchDetailStatsProps) {
  const stats: StatRow[] = [
    { label: "Sutlar", home: statistics.home_shots, away: statistics.away_shots },
    { label: "Isabetli Sutlar", home: statistics.home_shots_on_target, away: statistics.away_shots_on_target },
    { label: "Kornerler", home: statistics.home_corners, away: statistics.away_corners },
    { label: "Fauller", home: statistics.home_fouls, away: statistics.away_fouls },
    { label: "Sari Kartlar", home: statistics.home_yellow_cards, away: statistics.away_yellow_cards },
    { label: "Kirmizi Kartlar", home: statistics.home_red_cards, away: statistics.away_red_cards },
  ];

  const validStats = stats.filter((s) => s.home !== null && s.away !== null);

  if (validStats.length === 0) {
    return null;
  }

  return (
    <Card>
      <CardHeader>
        <CardTitle>Mac Istatistikleri</CardTitle>
      </CardHeader>

      <div className="space-y-4">
        {/* Team headers */}
        <div className="flex items-center justify-between text-sm font-semibold text-surface-700">
          <span>{homeTeamName}</span>
          <span>{awayTeamName}</span>
        </div>

        {validStats.map((stat) => (
          <div key={stat.label} className="space-y-1.5">
            <div className="flex items-center justify-between text-sm">
              <span className="font-medium tabular-nums">{stat.home}</span>
              <span className="text-surface-500">{stat.label}</span>
              <span className="font-medium tabular-nums">{stat.away}</span>
            </div>
            <StatBar home={stat.home ?? 0} away={stat.away ?? 0} />
          </div>
        ))}
      </div>
    </Card>
  );
}

export { MatchDetailStats };

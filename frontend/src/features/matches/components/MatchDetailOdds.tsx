import { Card, CardHeader, CardTitle, Badge } from "@/components/ui";
import { DataTable, type Column } from "@/components/common";
import { formatOdds } from "@/lib/utils";
import type { MatchOdds, MarketAggregate } from "@/types";

interface MatchDetailOddsProps {
  odds: MatchOdds[];
  aggregates: MarketAggregate[];
}

function MatchDetailOdds({ odds, aggregates }: MatchDetailOddsProps) {
  if (odds.length === 0) return null;

  const marketLabels: Record<string, string> = {
    "1X2": "1X2 (Mac Sonucu)",
    OU25: "Over/Under 2.5",
    AH: "Asya Handikap",
  };

  // Group odds by market type
  const marketTypes = [...new Set(odds.map((o) => o.market_type))];

  return (
    <div className="space-y-6">
      {marketTypes.map((marketType) => {
        const marketOdds = odds.filter((o) => o.market_type === marketType);
        const closingOdds = marketOdds.filter((o) => o.is_closing);
        const openingOdds = marketOdds.filter((o) => !o.is_closing);
        const displayOdds = closingOdds.length > 0 ? closingOdds : openingOdds;

        const agg = aggregates.find(
          (a) => a.market_type === marketType && a.is_closing === (closingOdds.length > 0),
        );

        const columns: Column<MatchOdds>[] = [
          {
            key: "bookmaker",
            header: "Bahisci",
            render: (o) => <span className="font-medium">{o.bookmaker_name}</span>,
          },
          {
            key: "outcome_1",
            header: marketType === "1X2" ? "1 (Ev)" : marketType === "OU25" ? "Over" : "1",
            render: (o) => <span className="tabular-nums">{formatOdds(o.outcome_1)}</span>,
            className: "text-right",
            headerClassName: "text-right",
          },
        ];

        if (marketType === "1X2") {
          columns.push({
            key: "outcome_x",
            header: "X (Ber)",
            render: (o) => <span className="tabular-nums">{formatOdds(o.outcome_x)}</span>,
            className: "text-right",
            headerClassName: "text-right",
          });
        }

        columns.push({
          key: "outcome_2",
          header: marketType === "1X2" ? "2 (Dep)" : marketType === "OU25" ? "Under" : "2",
          render: (o) => <span className="tabular-nums">{formatOdds(o.outcome_2)}</span>,
          className: "text-right",
          headerClassName: "text-right",
        });

        if (marketType === "AH") {
          columns.push({
            key: "handicap",
            header: "Handikap",
            render: (o) => (
              <span className="tabular-nums">{o.handicap_value !== null ? o.handicap_value : "-"}</span>
            ),
            className: "text-right",
            headerClassName: "text-right",
          });
        }

        return (
          <Card key={marketType} padding="none">
            <CardHeader className="px-4 pt-4 sm:px-6 sm:pt-6">
              <CardTitle>{marketLabels[marketType] ?? marketType}</CardTitle>
              <Badge variant="primary" size="sm">
                {closingOdds.length > 0 ? "Kapanis" : "Acilis"}
              </Badge>
            </CardHeader>

            <DataTable
              columns={columns}
              data={displayOdds}
              keyExtractor={(o) => `${o.bookmaker_name}-${o.is_closing}`}
            />

            {/* Aggregate row */}
            {agg && (
              <div className="border-t border-surface-200 bg-surface-50 px-4 py-3 text-sm">
                <div className="flex items-center justify-between">
                  <span className="font-semibold text-surface-700">Piyasa Ozeti</span>
                  <div className="flex gap-6">
                    <div>
                      <span className="text-surface-500">Max: </span>
                      <span className="font-medium tabular-nums">
                        {formatOdds(agg.max_outcome_1)}
                        {agg.max_outcome_x !== null && ` / ${formatOdds(agg.max_outcome_x)}`}
                        {` / ${formatOdds(agg.max_outcome_2)}`}
                      </span>
                    </div>
                    <div>
                      <span className="text-surface-500">Ort: </span>
                      <span className="font-medium tabular-nums">
                        {formatOdds(agg.avg_outcome_1)}
                        {agg.avg_outcome_x !== null && ` / ${formatOdds(agg.avg_outcome_x)}`}
                        {` / ${formatOdds(agg.avg_outcome_2)}`}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            )}
          </Card>
        );
      })}
    </div>
  );
}

export { MatchDetailOdds };

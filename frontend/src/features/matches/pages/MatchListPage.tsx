import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useDocumentTitle } from "@/hooks";
import { PageHeader, DataTable, Pagination, LoadingSpinner, EmptyState, type Column } from "@/components/common";
import { Badge } from "@/components/ui";
import { formatDateShort, getMatchResult, formatNumber } from "@/lib/utils";
import { MatchFilters } from "../components/MatchFilters";
import { useMatches } from "../hooks/useMatches";
import type { MatchSummary, MatchFilters as MatchFiltersType } from "@/types";

function MatchListPage() {
  useDocumentTitle("Maclar");
  const navigate = useNavigate();
  const [filters, setFilters] = useState<MatchFiltersType>({ page: 1, page_size: 50 });

  const { data, isLoading, isError } = useMatches(filters);

  const columns: Column<MatchSummary>[] = [
    {
      key: "date",
      header: "Tarih",
      render: (m) => (
        <span className="text-surface-500">{formatDateShort(m.date)}</span>
      ),
    },
    {
      key: "league",
      header: "Lig",
      render: (m) => <span className="font-medium text-surface-700">{m.league_name}</span>,
    },
    {
      key: "season",
      header: "Sezon",
      render: (m) => <span className="text-surface-500">{m.season_name}</span>,
    },
    {
      key: "home",
      header: "Ev Sahibi",
      render: (m) => <span className="font-medium">{m.home_team_name}</span>,
    },
    {
      key: "score",
      header: "Skor",
      render: (m) => {
        if (m.full_time_home_goals === null || m.full_time_away_goals === null) {
          return <span className="text-surface-400">-</span>;
        }
        return (
          <span className="font-bold tabular-nums">
            {m.full_time_home_goals} - {m.full_time_away_goals}
          </span>
        );
      },
      className: "text-center",
      headerClassName: "text-center",
    },
    {
      key: "away",
      header: "Deplasman",
      render: (m) => <span className="font-medium">{m.away_team_name}</span>,
    },
    {
      key: "result",
      header: "Sonuc",
      render: (m) => {
        const result = getMatchResult(m.full_time_home_goals, m.full_time_away_goals);
        if (!result) return <span className="text-surface-400">-</span>;
        return (
          <Badge
            variant={result === "H" ? "success" : result === "A" ? "danger" : "warning"}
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
    <div className="space-y-6">
      <PageHeader
        title="Maclar"
        description={
          data?.meta
            ? `Toplam ${formatNumber(data.meta.total_count)} mac`
            : "Tum maclari goruntuleyin ve filtreleyin"
        }
      />

      <MatchFilters filters={filters} onFilterChange={setFilters} />

      {isError && (
        <div className="rounded-lg border border-danger-500/20 bg-danger-500/5 p-4 text-sm text-danger-600">
          Maclar yuklenirken bir hata olustu.
        </div>
      )}

      {isLoading ? (
        <LoadingSpinner text="Maclar yukleniyor..." />
      ) : !data?.data?.length ? (
        <EmptyState
          title="Mac bulunamadi"
          description="Secilen filtrelere uygun mac bulunamadi."
        />
      ) : (
        <>
          <DataTable
            columns={columns}
            data={data.data}
            keyExtractor={(m) => m.id}
            onRowClick={(m) => navigate(`/matches/${m.id}`)}
          />
          {data.meta && (
            <Pagination
              currentPage={data.meta.page}
              totalPages={data.meta.total_pages}
              onPageChange={(page) => setFilters((prev) => ({ ...prev, page }))}
            />
          )}
        </>
      )}
    </div>
  );
}

export default MatchListPage;

import { useDocumentTitle } from "@/hooks";
import { PageHeader } from "@/components/common";
import { StatsGrid } from "../components/StatsGrid";
import { RecentMatchesTable } from "../components/RecentMatchesTable";
import { useDashboardStats, useRecentMatches } from "../hooks/useDashboardData";

function DashboardPage() {
  useDocumentTitle("Dashboard");
  const { stats, isLoading: statsLoading, isError } = useDashboardStats();
  const { data: recentMatchesData, isLoading: matchesLoading } = useRecentMatches();

  return (
    <div className="space-y-8">
      <PageHeader
        title="Dashboard"
        description="Futbol analiz platformuna genel bakis"
      />

      {isError && (
        <div className="rounded-lg border border-danger-500/20 bg-danger-500/5 p-4 text-sm text-danger-600">
          Veriler yuklenirken bir hata olustu. API sunucusunun calistigindan emin olun.
        </div>
      )}

      <StatsGrid stats={stats} isLoading={statsLoading} />

      <RecentMatchesTable
        matches={recentMatchesData?.data ?? []}
        isLoading={matchesLoading}
      />
    </div>
  );
}

export default DashboardPage;

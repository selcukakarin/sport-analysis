import { useState } from "react";
import { Search, Users } from "lucide-react";
import { useDocumentTitle, useDebounce } from "@/hooks";
import { PageHeader, Pagination, LoadingSpinner, EmptyState } from "@/components/common";
import { Input, Select, Card } from "@/components/ui";
import { useTeams } from "../hooks/useTeams";
import { useCountries } from "@/features/leagues/hooks/useLeagues";
import { formatNumber } from "@/lib/utils";
import type { TeamFilters } from "@/types";

function TeamsPage() {
  useDocumentTitle("Takimlar");
  const [filters, setFilters] = useState<TeamFilters>({ page: 1, page_size: 50 });
  const [searchInput, setSearchInput] = useState("");
  const debouncedSearch = useDebounce(searchInput, 400);

  const effectiveFilters: TeamFilters = {
    ...filters,
    search: debouncedSearch || undefined,
  };

  const { data, isLoading, isError } = useTeams(effectiveFilters);
  const { data: countriesData } = useCountries();

  const countryOptions = [
    { value: "", label: "Tum ulkeler" },
    ...(countriesData?.data?.map((c) => ({
      value: c.id,
      label: `${c.name}`,
    })) ?? []),
  ];

  return (
    <div className="space-y-6">
      <PageHeader
        title="Takimlar"
        description={
          data?.meta
            ? `Toplam ${formatNumber(data.meta.total_count)} takim`
            : "Tum takimlari goruntuleyin ve arayin"
        }
      />

      {/* Filters */}
      <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
        <Input
          label="Takim Ara"
          placeholder="Takim adi yazin..."
          value={searchInput}
          onChange={(e) => {
            setSearchInput(e.target.value);
            setFilters((prev) => ({ ...prev, page: 1 }));
          }}
          leftAddon={<Search className="h-4 w-4" />}
          className="sm:w-64"
        />
        <Select
          label="Ulke"
          options={countryOptions}
          value={filters.country_id ?? ""}
          onChange={(e) => {
            const val = e.target.value;
            setFilters((prev) => ({
              ...prev,
              country_id: val ? Number(val) : undefined,
              page: 1,
            }));
          }}
          className="sm:w-48"
        />
      </div>

      {isError && (
        <div className="rounded-lg border border-danger-500/20 bg-danger-500/5 p-4 text-sm text-danger-600">
          Takimlar yuklenirken bir hata olustu.
        </div>
      )}

      {isLoading ? (
        <LoadingSpinner text="Takimlar yukleniyor..." />
      ) : !data?.data?.length ? (
        <EmptyState
          title="Takim bulunamadi"
          description="Secilen filtrelere uygun takim bulunamadi."
        />
      ) : (
        <>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
            {data.data.map((team) => (
              <Card key={team.id} hover padding="sm" className="flex items-center gap-3">
                <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-surface-100 text-surface-500">
                  <Users className="h-5 w-5" />
                </div>
                <div className="min-w-0">
                  <p className="truncate font-semibold text-surface-900">{team.name}</p>
                  <p className="text-sm text-surface-500">{team.country_name}</p>
                </div>
              </Card>
            ))}
          </div>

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

export default TeamsPage;

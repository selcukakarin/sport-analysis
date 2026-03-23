import { useState } from "react";
import { useDocumentTitle } from "@/hooks";
import { PageHeader, LoadingSpinner, EmptyState } from "@/components/common";
import { Select } from "@/components/ui";
import { LeagueCard } from "../components/LeagueCard";
import { useLeagues, useCountries } from "../hooks/useLeagues";
import type { LeagueFilters } from "@/types";

function LeaguesPage() {
  useDocumentTitle("Ligler");
  const [filters, setFilters] = useState<LeagueFilters>({});

  const { data: countriesData } = useCountries();
  const { data, isLoading, isError } = useLeagues(filters);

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
        title="Ligler"
        description="Tum futbol liglerini goruntuleyin"
        actions={
          <Select
            options={countryOptions}
            value={filters.country_id ?? ""}
            onChange={(e) => {
              const val = e.target.value;
              setFilters((prev) => ({
                ...prev,
                country_id: val ? Number(val) : undefined,
              }));
            }}
            className="w-48"
          />
        }
      />

      {isError && (
        <div className="rounded-lg border border-danger-500/20 bg-danger-500/5 p-4 text-sm text-danger-600">
          Ligler yuklenirken bir hata olustu.
        </div>
      )}

      {isLoading ? (
        <LoadingSpinner text="Ligler yukleniyor..." />
      ) : !data?.data?.length ? (
        <EmptyState
          title="Lig bulunamadi"
          description="Secilen filtrelere uygun lig bulunamadi."
        />
      ) : (
        <div className="space-y-3">
          {data.data.map((league) => (
            <LeagueCard key={league.id} league={league} />
          ))}
        </div>
      )}
    </div>
  );
}

export default LeaguesPage;

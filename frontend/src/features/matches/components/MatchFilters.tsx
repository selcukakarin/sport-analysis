import { Select, Input } from "@/components/ui";
import { useQuery } from "@tanstack/react-query";
import { leagueApi, seasonApi } from "@/api";
import type { MatchFilters as MatchFiltersType } from "@/types";

interface MatchFiltersProps {
  filters: MatchFiltersType;
  onFilterChange: (filters: MatchFiltersType) => void;
}

function MatchFilters({ filters, onFilterChange }: MatchFiltersProps) {
  const { data: leaguesData } = useQuery({
    queryKey: ["leagues"],
    queryFn: () => leagueApi.getAll(),
    staleTime: 5 * 60 * 1000,
  });

  const { data: seasonsData } = useQuery({
    queryKey: ["seasons"],
    queryFn: () => seasonApi.getAll(),
    staleTime: 5 * 60 * 1000,
  });

  const leagueOptions = [
    { value: "", label: "Tum ligler" },
    ...(leaguesData?.data?.map((l) => ({ value: l.id, label: l.name })) ?? []),
  ];

  const seasonOptions = [
    { value: "", label: "Tum sezonlar" },
    ...(seasonsData?.data?.map((s) => ({ value: s.id, label: s.name })) ?? []),
  ];

  const handleChange = (key: keyof MatchFiltersType, value: string) => {
    onFilterChange({
      ...filters,
      [key]: value || undefined,
      ...(key !== "page" ? { page: 1 } : {}),
    });
  };

  return (
    <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
      <Select
        label="Lig"
        options={leagueOptions}
        value={filters.league_id ?? ""}
        onChange={(e) => handleChange("league_id", e.target.value)}
        className="sm:w-56"
      />
      <Select
        label="Sezon"
        options={seasonOptions}
        value={filters.season_id ?? ""}
        onChange={(e) => handleChange("season_id", e.target.value)}
        className="sm:w-44"
      />
      <Input
        label="Baslangic Tarihi"
        type="date"
        value={filters.date_from ?? ""}
        onChange={(e) => handleChange("date_from", e.target.value)}
        className="sm:w-40"
      />
      <Input
        label="Bitis Tarihi"
        type="date"
        value={filters.date_to ?? ""}
        onChange={(e) => handleChange("date_to", e.target.value)}
        className="sm:w-40"
      />
    </div>
  );
}

export { MatchFilters };

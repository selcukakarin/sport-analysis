import { useQuery } from "@tanstack/react-query";
import { leagueApi, countryApi } from "@/api";
import type { LeagueFilters } from "@/types";

export const leagueKeys = {
  all: ["leagues"] as const,
  lists: () => [...leagueKeys.all, "list"] as const,
  list: (filters?: LeagueFilters) => [...leagueKeys.lists(), filters] as const,
  details: () => [...leagueKeys.all, "detail"] as const,
  detail: (id: number) => [...leagueKeys.details(), id] as const,
};

export function useLeagues(filters?: LeagueFilters) {
  return useQuery({
    queryKey: leagueKeys.list(filters),
    queryFn: () => leagueApi.getAll(filters),
    staleTime: 5 * 60 * 1000,
  });
}

export function useLeague(id: number) {
  return useQuery({
    queryKey: leagueKeys.detail(id),
    queryFn: () => leagueApi.getById(id),
    enabled: !!id,
  });
}

export function useCountries() {
  return useQuery({
    queryKey: ["countries"],
    queryFn: () => countryApi.getAll(),
    staleTime: 10 * 60 * 1000,
  });
}

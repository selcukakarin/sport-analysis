import { useQuery } from "@tanstack/react-query";
import { countryApi, leagueApi, seasonApi, teamApi, bookmakerApi, matchApi } from "@/api";

export const dashboardKeys = {
  all: ["dashboard"] as const,
  stats: () => [...dashboardKeys.all, "stats"] as const,
  recentMatches: () => [...dashboardKeys.all, "recent-matches"] as const,
};

export function useDashboardStats() {
  const countries = useQuery({
    queryKey: ["countries"],
    queryFn: () => countryApi.getAll(),
    staleTime: 5 * 60 * 1000,
  });

  const leagues = useQuery({
    queryKey: ["leagues"],
    queryFn: () => leagueApi.getAll(),
    staleTime: 5 * 60 * 1000,
  });

  const seasons = useQuery({
    queryKey: ["seasons"],
    queryFn: () => seasonApi.getAll(),
    staleTime: 5 * 60 * 1000,
  });

  const teams = useQuery({
    queryKey: ["teams", "stats"],
    queryFn: () => teamApi.getAll({ page: 1, page_size: 1 }),
    staleTime: 5 * 60 * 1000,
  });

  const bookmakers = useQuery({
    queryKey: ["bookmakers"],
    queryFn: () => bookmakerApi.getAll(),
    staleTime: 5 * 60 * 1000,
  });

  const matches = useQuery({
    queryKey: ["matches", "stats"],
    queryFn: () => matchApi.getAll({ page: 1, page_size: 1 }),
    staleTime: 5 * 60 * 1000,
  });

  const isLoading =
    countries.isLoading ||
    leagues.isLoading ||
    seasons.isLoading ||
    teams.isLoading ||
    bookmakers.isLoading ||
    matches.isLoading;

  const isError =
    countries.isError ||
    leagues.isError ||
    seasons.isError ||
    teams.isError ||
    bookmakers.isError ||
    matches.isError;

  return {
    isLoading,
    isError,
    stats: {
      countries: countries.data?.data?.length ?? 0,
      leagues: leagues.data?.data?.length ?? 0,
      seasons: seasons.data?.data?.length ?? 0,
      teams: teams.data?.meta?.total_count ?? 0,
      bookmakers: bookmakers.data?.data?.length ?? 0,
      matches: matches.data?.meta?.total_count ?? 0,
    },
  };
}

export function useRecentMatches() {
  return useQuery({
    queryKey: dashboardKeys.recentMatches(),
    queryFn: () => matchApi.getAll({ page: 1, page_size: 10 }),
    staleTime: 60 * 1000,
  });
}

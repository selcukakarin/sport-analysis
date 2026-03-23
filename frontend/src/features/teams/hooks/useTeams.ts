import { useQuery } from "@tanstack/react-query";
import { teamApi } from "@/api";
import type { TeamFilters } from "@/types";

export const teamKeys = {
  all: ["teams"] as const,
  lists: () => [...teamKeys.all, "list"] as const,
  list: (filters: TeamFilters) => [...teamKeys.lists(), filters] as const,
  details: () => [...teamKeys.all, "detail"] as const,
  detail: (id: number) => [...teamKeys.details(), id] as const,
};

export function useTeams(filters: TeamFilters) {
  return useQuery({
    queryKey: teamKeys.list(filters),
    queryFn: () => teamApi.getAll(filters),
    staleTime: 30 * 1000,
    placeholderData: (prev) => prev,
  });
}

export function useTeam(id: number) {
  return useQuery({
    queryKey: teamKeys.detail(id),
    queryFn: () => teamApi.getById(id),
    enabled: !!id,
  });
}

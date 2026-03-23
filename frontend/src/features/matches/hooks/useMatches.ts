import { useQuery } from "@tanstack/react-query";
import { matchApi } from "@/api";
import type { MatchFilters } from "@/types";

export const matchKeys = {
  all: ["matches"] as const,
  lists: () => [...matchKeys.all, "list"] as const,
  list: (filters: MatchFilters) => [...matchKeys.lists(), filters] as const,
  details: () => [...matchKeys.all, "detail"] as const,
  detail: (id: number) => [...matchKeys.details(), id] as const,
};

export function useMatches(filters: MatchFilters) {
  return useQuery({
    queryKey: matchKeys.list(filters),
    queryFn: () => matchApi.getAll(filters),
    staleTime: 30 * 1000,
    placeholderData: (prev) => prev,
  });
}

export function useMatch(id: number) {
  return useQuery({
    queryKey: matchKeys.detail(id),
    queryFn: () => matchApi.getById(id),
    enabled: !!id,
  });
}

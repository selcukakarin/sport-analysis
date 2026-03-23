import { apiClient } from "../client";
import type { ApiResponse } from "@/types/common";
import type { LeagueSummary, LeagueDetail, LeagueFilters } from "@/types/models";

export const leagueApi = {
  getAll: async (filters?: LeagueFilters): Promise<ApiResponse<LeagueSummary[]>> => {
    const response = await apiClient.get<ApiResponse<LeagueSummary[]>>("/leagues/", {
      params: filters,
    });
    return response.data;
  },

  getById: async (id: number): Promise<ApiResponse<LeagueDetail>> => {
    const response = await apiClient.get<ApiResponse<LeagueDetail>>(`/leagues/${id}/`);
    return response.data;
  },
};

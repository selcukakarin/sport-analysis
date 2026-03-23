import { apiClient } from "../client";
import type { ApiResponse, PaginatedResponse } from "@/types/common";
import type { MatchSummary, MatchDetail, MatchFilters } from "@/types/models";

export const matchApi = {
  getAll: async (filters?: MatchFilters): Promise<PaginatedResponse<MatchSummary>> => {
    const response = await apiClient.get<PaginatedResponse<MatchSummary>>("/matches/", {
      params: filters,
    });
    return response.data;
  },

  getById: async (id: number): Promise<ApiResponse<MatchDetail>> => {
    const response = await apiClient.get<ApiResponse<MatchDetail>>(`/matches/${id}/`);
    return response.data;
  },
};

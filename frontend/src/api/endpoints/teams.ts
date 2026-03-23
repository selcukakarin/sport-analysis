import { apiClient } from "../client";
import type { ApiResponse, PaginatedResponse } from "@/types/common";
import type { TeamSummary, TeamDetail, TeamFilters } from "@/types/models";

export const teamApi = {
  getAll: async (filters?: TeamFilters): Promise<PaginatedResponse<TeamSummary>> => {
    const response = await apiClient.get<PaginatedResponse<TeamSummary>>("/teams/", {
      params: filters,
    });
    return response.data;
  },

  getById: async (id: number): Promise<ApiResponse<TeamDetail>> => {
    const response = await apiClient.get<ApiResponse<TeamDetail>>(`/teams/${id}/`);
    return response.data;
  },
};

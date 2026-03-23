import { apiClient } from "../client";
import type { ApiResponse } from "@/types/common";
import type { Season } from "@/types/models";

export const seasonApi = {
  getAll: async (): Promise<ApiResponse<Season[]>> => {
    const response = await apiClient.get<ApiResponse<Season[]>>("/seasons/");
    return response.data;
  },

  getById: async (id: number): Promise<ApiResponse<Season>> => {
    const response = await apiClient.get<ApiResponse<Season>>(`/seasons/${id}/`);
    return response.data;
  },
};

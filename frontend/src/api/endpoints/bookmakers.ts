import { apiClient } from "../client";
import type { ApiResponse } from "@/types/common";
import type { Bookmaker } from "@/types/models";

export const bookmakerApi = {
  getAll: async (isActive?: boolean): Promise<ApiResponse<Bookmaker[]>> => {
    const response = await apiClient.get<ApiResponse<Bookmaker[]>>("/bookmakers/", {
      params: isActive !== undefined ? { is_active: isActive } : undefined,
    });
    return response.data;
  },

  getById: async (id: number): Promise<ApiResponse<Bookmaker>> => {
    const response = await apiClient.get<ApiResponse<Bookmaker>>(`/bookmakers/${id}/`);
    return response.data;
  },
};

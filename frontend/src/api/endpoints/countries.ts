import { apiClient } from "../client";
import type { ApiResponse } from "@/types/common";
import type { Country } from "@/types/models";

export const countryApi = {
  getAll: async (): Promise<ApiResponse<Country[]>> => {
    const response = await apiClient.get<ApiResponse<Country[]>>("/countries/");
    return response.data;
  },

  getById: async (id: number): Promise<ApiResponse<Country>> => {
    const response = await apiClient.get<ApiResponse<Country>>(`/countries/${id}/`);
    return response.data;
  },
};

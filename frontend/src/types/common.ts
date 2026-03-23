/** Standard API success response */
export interface ApiResponse<T> {
  status: "success";
  data: T;
  meta?: PaginationMeta;
}

/** Standard API error response */
export interface ApiErrorResponse {
  status: "error";
  message: string;
  errors?: Record<string, string[]>;
  code: string;
}

/** Pagination metadata from API */
export interface PaginationMeta {
  page: number;
  page_size: number;
  total_count: number;
  total_pages: number;
}

/** Paginated API response */
export type PaginatedResponse<T> = ApiResponse<T[]>;

/** Entity ID type */
export type EntityId = number;

/** Generic select option */
export interface SelectOption {
  value: string | number;
  label: string;
}

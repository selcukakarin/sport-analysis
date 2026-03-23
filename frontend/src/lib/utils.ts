import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

/** Merge Tailwind CSS classes with clsx */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/** Format a date string to locale */
export function formatDate(dateStr: string, locale = "tr-TR"): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString(locale, {
    year: "numeric",
    month: "long",
    day: "numeric",
  });
}

/** Format a date string to short format */
export function formatDateShort(dateStr: string, locale = "tr-TR"): string {
  const date = new Date(dateStr);
  return date.toLocaleDateString(locale, {
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  });
}

/** Format a number with locale */
export function formatNumber(num: number, locale = "tr-TR"): string {
  return num.toLocaleString(locale);
}

/** Format odds value to 2 decimal places (API returns decimals as strings) */
export function formatOdds(value: string | number | null): string {
  if (value === null || value === undefined) return "-";
  const num = typeof value === "string" ? parseFloat(value) : value;
  if (isNaN(num)) return "-";
  return num.toFixed(2);
}

/** Get match result label */
export function getMatchResult(homeScore: number | null, awayScore: number | null): string | null {
  if (homeScore === null || awayScore === null) return null;
  if (homeScore > awayScore) return "H";
  if (homeScore < awayScore) return "A";
  return "D";
}

/** Get result color class */
export function getResultColor(result: string | null): string {
  switch (result) {
    case "H":
      return "text-success-600 bg-success-500/10";
    case "A":
      return "text-danger-600 bg-danger-500/10";
    case "D":
      return "text-warning-600 bg-warning-500/10";
    default:
      return "text-surface-500 bg-surface-100";
  }
}

/** Debounce a value */
export function debounce<T extends (...args: Parameters<T>) => void>(
  func: T,
  wait: number,
): (...args: Parameters<T>) => void {
  let timeoutId: ReturnType<typeof setTimeout>;
  return (...args: Parameters<T>) => {
    clearTimeout(timeoutId);
    timeoutId = setTimeout(() => func(...args), wait);
  };
}

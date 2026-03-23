import { type ReactNode } from "react";
import { cn } from "@/lib/utils";

interface StatCardProps {
  title: string;
  value: string | number;
  icon: ReactNode;
  description?: string;
  trend?: {
    value: number;
    isPositive: boolean;
  };
  className?: string;
}

function StatCard({ title, value, icon, description, trend, className }: StatCardProps) {
  return (
    <div
      className={cn(
        "rounded-xl border border-surface-200 bg-white p-5 shadow-card",
        "transition-all duration-200 hover:shadow-card-hover",
        className,
      )}
    >
      <div className="flex items-start justify-between">
        <div className="space-y-1">
          <p className="text-sm font-medium text-surface-500">{title}</p>
          <p className="text-2xl font-bold tracking-tight text-surface-900">
            {typeof value === "number" ? value.toLocaleString("tr-TR") : value}
          </p>
        </div>
        <div className="rounded-lg bg-brand-50 p-2.5 text-brand-600">
          {icon}
        </div>
      </div>
      {(description || trend) && (
        <div className="mt-3 flex items-center gap-2 text-sm">
          {trend && (
            <span
              className={cn(
                "font-medium",
                trend.isPositive ? "text-success-600" : "text-danger-600",
              )}
            >
              {trend.isPositive ? "+" : ""}
              {trend.value}%
            </span>
          )}
          {description && (
            <span className="text-surface-500">{description}</span>
          )}
        </div>
      )}
    </div>
  );
}

export { StatCard };
export type { StatCardProps };

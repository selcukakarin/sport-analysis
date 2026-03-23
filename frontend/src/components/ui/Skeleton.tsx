import { cn } from "@/lib/utils";

interface SkeletonProps {
  className?: string;
  width?: string | number;
  height?: string | number;
  rounded?: "sm" | "md" | "lg" | "full";
}

function Skeleton({ className, width, height, rounded = "md" }: SkeletonProps) {
  const roundedMap = {
    sm: "rounded-sm",
    md: "rounded-md",
    lg: "rounded-lg",
    full: "rounded-full",
  };

  return (
    <div
      className={cn(
        "animate-pulse bg-surface-200",
        roundedMap[rounded],
        className,
      )}
      style={{ width, height }}
      aria-hidden="true"
    />
  );
}

export { Skeleton };
export type { SkeletonProps };

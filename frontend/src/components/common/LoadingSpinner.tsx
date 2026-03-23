import { cn } from "@/lib/utils";
import { Loader2 } from "lucide-react";

interface LoadingSpinnerProps {
  size?: "sm" | "md" | "lg";
  className?: string;
  text?: string;
}

const sizeMap = {
  sm: "h-4 w-4",
  md: "h-8 w-8",
  lg: "h-12 w-12",
};

function LoadingSpinner({ size = "md", className, text }: LoadingSpinnerProps) {
  return (
    <div
      className={cn("flex flex-col items-center justify-center gap-3 py-12", className)}
      role="status"
      aria-label="Yukleniyor"
    >
      <Loader2 className={cn("animate-spin text-brand-600", sizeMap[size])} />
      {text && <p className="text-sm text-surface-500">{text}</p>}
      <span className="sr-only">Yukleniyor...</span>
    </div>
  );
}

export { LoadingSpinner };
export type { LoadingSpinnerProps };

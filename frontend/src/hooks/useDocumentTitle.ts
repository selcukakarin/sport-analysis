import { useEffect } from "react";

const APP_NAME = import.meta.env.VITE_APP_NAME || "Sport Analysis";

export function useDocumentTitle(title: string) {
  useEffect(() => {
    const previousTitle = document.title;
    document.title = `${title} | ${APP_NAME}`;
    return () => {
      document.title = previousTitle;
    };
  }, [title]);
}

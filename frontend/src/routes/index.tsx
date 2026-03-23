import { createBrowserRouter, Navigate } from "react-router-dom";
import { lazy, Suspense } from "react";
import { AppLayout } from "@/components/layout";
import { LoadingSpinner } from "@/components/common";

// Lazy loading for code splitting
const DashboardPage = lazy(() => import("@/features/dashboard/pages/DashboardPage"));
const LeaguesPage = lazy(() => import("@/features/leagues/pages/LeaguesPage"));
const MatchListPage = lazy(() => import("@/features/matches/pages/MatchListPage"));
const MatchDetailPage = lazy(() => import("@/features/matches/pages/MatchDetailPage"));
const TeamsPage = lazy(() => import("@/features/teams/pages/TeamsPage"));

function SuspenseWrapper({ children }: { children: React.ReactNode }) {
  return (
    <Suspense fallback={<LoadingSpinner size="lg" text="Sayfa yukleniyor..." />}>
      {children}
    </Suspense>
  );
}

export const router = createBrowserRouter([
  {
    path: "/",
    element: <AppLayout />,
    children: [
      {
        index: true,
        element: (
          <SuspenseWrapper>
            <DashboardPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: "leagues",
        element: (
          <SuspenseWrapper>
            <LeaguesPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: "matches",
        children: [
          {
            index: true,
            element: (
              <SuspenseWrapper>
                <MatchListPage />
              </SuspenseWrapper>
            ),
          },
          {
            path: ":id",
            element: (
              <SuspenseWrapper>
                <MatchDetailPage />
              </SuspenseWrapper>
            ),
          },
        ],
      },
      {
        path: "teams",
        element: (
          <SuspenseWrapper>
            <TeamsPage />
          </SuspenseWrapper>
        ),
      },
      {
        path: "*",
        element: <Navigate to="/" replace />,
      },
    ],
  },
]);

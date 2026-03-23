import { Globe, Trophy, Calendar, Users, Landmark, Percent } from "lucide-react";
import { StatCard } from "@/components/ui";
import { Skeleton } from "@/components/ui";

interface StatsGridProps {
  stats: {
    countries: number;
    leagues: number;
    seasons: number;
    teams: number;
    bookmakers: number;
    matches: number;
  };
  isLoading: boolean;
}

function StatsGrid({ stats, isLoading }: StatsGridProps) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <Skeleton key={i} className="h-[120px] w-full" rounded="lg" />
        ))}
      </div>
    );
  }

  const items = [
    {
      title: "Toplam Mac",
      value: stats.matches,
      icon: <Calendar className="h-5 w-5" />,
      description: "Kayitli mac sayisi",
    },
    {
      title: "Ligler",
      value: stats.leagues,
      icon: <Trophy className="h-5 w-5" />,
      description: "Aktif lig sayisi",
    },
    {
      title: "Takimlar",
      value: stats.teams,
      icon: <Users className="h-5 w-5" />,
      description: "Kayitli takim sayisi",
    },
    {
      title: "Sezonlar",
      value: stats.seasons,
      icon: <Landmark className="h-5 w-5" />,
      description: "1993'ten bugune",
    },
    {
      title: "Ulkeler",
      value: stats.countries,
      icon: <Globe className="h-5 w-5" />,
      description: "Kapsanan ulke sayisi",
    },
    {
      title: "Bahisciler",
      value: stats.bookmakers,
      icon: <Percent className="h-5 w-5" />,
      description: "Kayitli bahis sirketi",
    },
  ];

  return (
    <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
      {items.map((item) => (
        <StatCard key={item.title} {...item} />
      ))}
    </div>
  );
}

export { StatsGrid };

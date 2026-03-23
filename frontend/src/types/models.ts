import type { EntityId } from "./common";

/** Country model */
export interface Country {
  id: EntityId;
  name: string;
  code: string;
}

/** League summary (list) */
export interface LeagueSummary {
  id: EntityId;
  name: string;
  code: string;
  tier: number;
  is_active: boolean;
  country_name: string;
  country_code: string;
}

/** League detail */
export interface LeagueDetail extends LeagueSummary {
  country: Country;
}

/** Season model */
export interface Season {
  id: EntityId;
  name: string;
  code: string;
  start_year: number;
  end_year: number;
}

/** Team summary (list) */
export interface TeamSummary {
  id: EntityId;
  name: string;
  country_name: string;
}

/** Team detail */
export interface TeamDetail extends TeamSummary {
  country: Country;
  aliases: string[];
}

/** Bookmaker model */
export interface Bookmaker {
  id: EntityId;
  name: string;
  code: string;
  is_active: boolean;
}

/** Match summary (list) */
export interface MatchSummary {
  id: EntityId;
  date: string;
  time: string;
  league_name: string;
  league_code: string;
  season_name: string;
  home_team_name: string;
  away_team_name: string;
  full_time_home_goals: number | null;
  full_time_away_goals: number | null;
  full_time_result: string | null;
  half_time_home_goals: number | null;
  half_time_away_goals: number | null;
  half_time_result: string | null;
  score: string | null;
}

/** Match statistics */
export interface MatchStatistics {
  home_shots: number | null;
  away_shots: number | null;
  home_shots_on_target: number | null;
  away_shots_on_target: number | null;
  home_corners: number | null;
  away_corners: number | null;
  home_fouls: number | null;
  away_fouls: number | null;
  home_yellow_cards: number | null;
  away_yellow_cards: number | null;
  home_red_cards: number | null;
  away_red_cards: number | null;
}

/** Match odds (API returns decimal values as strings) */
export interface MatchOdds {
  bookmaker_name: string;
  bookmaker_code: string;
  market_type: "1X2" | "OU25" | "AH";
  is_closing: boolean;
  outcome_1: string | null;
  outcome_x: string | null;
  outcome_2: string | null;
  handicap_value: string | null;
}

/** Market aggregate (API returns decimal values as strings) */
export interface MarketAggregate {
  market_type: "1X2" | "OU25" | "AH";
  is_closing: boolean;
  max_outcome_1: string | null;
  max_outcome_x: string | null;
  max_outcome_2: string | null;
  avg_outcome_1: string | null;
  avg_outcome_x: string | null;
  avg_outcome_2: string | null;
}

/** Match detail (with nested data) */
export interface MatchDetail {
  id: EntityId;
  date: string;
  time: string;
  league: LeagueSummary;
  season: Season;
  home_team: TeamSummary;
  away_team: TeamSummary;
  full_time_home_goals: number | null;
  full_time_away_goals: number | null;
  full_time_result: string | null;
  half_time_home_goals: number | null;
  half_time_away_goals: number | null;
  half_time_result: string | null;
  score: string | null;
  referee: string;
  statistics: MatchStatistics | null;
  odds: MatchOdds[];
  market_aggregates: MarketAggregate[];
}

/** Match filters */
export interface MatchFilters {
  league_id?: number;
  season_id?: number;
  team_id?: number;
  date_from?: string;
  date_to?: string;
  page?: number;
  page_size?: number;
}

/** Team filters */
export interface TeamFilters {
  country_id?: number;
  search?: string;
  page?: number;
  page_size?: number;
}

/** League filters */
export interface LeagueFilters {
  country_id?: number;
  is_active?: boolean;
}

"""
Data import constants.

football-data.co.uk lig kodları, ülke eşlemeleri, bahis şirketi tanımları
ve CSV sütun eşleme haritaları.
"""

# --------------------------------------------------------------------------
# Ülke tanımları: code → name
# --------------------------------------------------------------------------
COUNTRIES: dict[str, str] = {
    "EN": "England",
    "SC": "Scotland",
    "DE": "Germany",
    "IT": "Italy",
    "ES": "Spain",
    "FR": "France",
    "NL": "Netherlands",
    "BE": "Belgium",
    "PT": "Portugal",
    "TR": "Turkey",
    "GR": "Greece",
}


# --------------------------------------------------------------------------
# Lig tanımları: code → (name, country_code, tier)
# --------------------------------------------------------------------------
LEAGUES: dict[str, tuple[str, str, int]] = {
    # İngiltere
    "E0": ("Premier League", "EN", 1),
    "E1": ("Championship", "EN", 2),
    "E2": ("League One", "EN", 3),
    "E3": ("League Two", "EN", 4),
    "EC": ("Conference", "EN", 5),
    # İskoçya
    "SC0": ("Premiership", "SC", 1),
    "SC1": ("Championship", "SC", 2),
    "SC2": ("League One", "SC", 3),
    "SC3": ("League Two", "SC", 4),
    # Almanya
    "D1": ("Bundesliga", "DE", 1),
    "D2": ("2. Bundesliga", "DE", 2),
    # İtalya
    "I1": ("Serie A", "IT", 1),
    "I2": ("Serie B", "IT", 2),
    # İspanya
    "SP1": ("La Liga", "ES", 1),
    "SP2": ("Segunda División", "ES", 2),
    # Fransa
    "F1": ("Ligue 1", "FR", 1),
    "F2": ("Ligue 2", "FR", 2),
    # Hollanda
    "N1": ("Eredivisie", "NL", 1),
    # Belçika
    "B1": ("Jupiler Pro League", "BE", 1),
    # Portekiz
    "P1": ("Primeira Liga", "PT", 1),
    # Türkiye
    "T1": ("Süper Lig", "TR", 1),
    # Yunanistan
    "G1": ("Super League", "GR", 1),
}


# --------------------------------------------------------------------------
# Bahis şirketi tanımları: code → (name, is_active)
# is_active = güncel sezonlarda hâlâ veri sağlıyor mu
# --------------------------------------------------------------------------
BOOKMAKERS: dict[str, tuple[str, bool]] = {
    "B365": ("Bet365", True),
    "BW": ("Bet&Win (bwin)", True),
    "BF": ("Betfair Sportsbook", True),
    "BS": ("Blue Square", False),
    "GB": ("Gamebookers", False),
    "IW": ("Interwetten", True),
    "LB": ("Ladbrokes", False),
    "PS": ("Pinnacle", True),
    "SB": ("Sportingbet", False),
    "SJ": ("Stan James", False),
    "SO": ("Sporting Odds", False),
    "SY": ("Stanleybet", False),
    "VC": ("VC Bet", False),
    "WH": ("William Hill", True),
    "1XB": ("1XBet", True),
    "BFE": ("Betfair Exchange", True),
    "BWD": ("Betfred", True),
    "BMGM": ("BetMGM", True),
    "BV": ("Betvictor", True),
    "CL": ("Coral", False),
    "PIN": ("Pinnacle (alt)", False),
}


# --------------------------------------------------------------------------
# football-data.co.uk URL pattern'i
# --------------------------------------------------------------------------
BASE_URL = "https://www.football-data.co.uk/mmz4281/{season_code}/{league_code}.csv"


# --------------------------------------------------------------------------
# Sezon aralığı ve üretim fonksiyonu
# --------------------------------------------------------------------------
FIRST_SEASON_START_YEAR = 1993
LATEST_SEASON_START_YEAR = 2024


def generate_season_code(*, start_year: int) -> str:
    """Sezon kodunu üretir.

    Args:
        start_year: Sezonun başlangıç yılı.

    Returns:
        4 karakterlik sezon kodu. Örnek: 1993 → "9394", 2024 → "2425"
    """
    end_year = start_year + 1
    return f"{start_year % 100:02d}{end_year % 100:02d}"


def generate_season_name(*, start_year: int) -> str:
    """Sezon adını üretir.

    Args:
        start_year: Sezonun başlangıç yılı.

    Returns:
        Sezon adı. Örnek: 1993 → "1993-94", 2024 → "2024-25"
    """
    end_year = start_year + 1
    return f"{start_year}-{end_year % 100:02d}"


def get_all_season_codes() -> list[tuple[int, str, str]]:
    """Tüm sezon bilgilerini döner.

    Returns:
        (start_year, code, name) tuple'larının listesi.
    """
    seasons = []
    for year in range(FIRST_SEASON_START_YEAR, LATEST_SEASON_START_YEAR + 1):
        code = generate_season_code(start_year=year)
        name = generate_season_name(start_year=year)
        seasons.append((year, code, name))
    return seasons


# --------------------------------------------------------------------------
# CSV sütun eşleme haritası
# CSV sütun adı → (model_alanı, hangi model)
# --------------------------------------------------------------------------

# Temel maç bilgileri
MATCH_COLUMN_MAP: dict[str, str] = {
    "Div": "_division",  # Lig kodu (zaten biliniyor, doğrulama için)
    "Date": "_date",
    "Time": "time",
    "HomeTeam": "_home_team",
    "AwayTeam": "_away_team",
    "FTHG": "full_time_home_goals",
    "FTAG": "full_time_away_goals",
    "FTR": "full_time_result",
    "HTHG": "half_time_home_goals",
    "HTAG": "half_time_away_goals",
    "HTR": "half_time_result",
    "Referee": "referee",
    # Alternatif isimler (bazı eski CSV'ler)
    "HG": "full_time_home_goals",
    "AG": "full_time_away_goals",
    "Res": "full_time_result",
}

# İstatistik sütunları
STATS_COLUMN_MAP: dict[str, str] = {
    "HS": "home_shots",
    "AS": "away_shots",
    "HST": "home_shots_on_target",
    "AST": "away_shots_on_target",
    "HC": "home_corners",
    "AC": "away_corners",
    "HF": "home_fouls",
    "AF": "away_fouls",
    "HY": "home_yellow_cards",
    "AY": "away_yellow_cards",
    "HR": "home_red_cards",
    "AR": "away_red_cards",
}


# --------------------------------------------------------------------------
# Bahis oranı sütun eşleme haritası
# Prefix → bookmaker_code eşlemesi
# --------------------------------------------------------------------------

# 1X2 market (Maç Sonucu) sütun pattern'leri
# Format: {prefix}H = Home, {prefix}D = Draw, {prefix}A = Away
# Kapanış oranları: {prefix}CH, {prefix}CD, {prefix}CA
ODDS_1X2_PREFIXES: dict[str, str] = {
    "B365": "B365",
    "BW": "BW",
    "BF": "BF",
    "BS": "BS",
    "GB": "GB",
    "IW": "IW",
    "LB": "LB",
    "PS": "PS",
    "Pin": "PS",  # Pinnacle alternatif prefix
    "SB": "SB",
    "SJ": "SJ",
    "SO": "SO",
    "SY": "SY",
    "VC": "VC",
    "WH": "WH",
    "1XB": "1XB",
}

# Betfair Exchange oranları farklı format
BETFAIR_EXCHANGE_1X2 = {
    "home": "BFEH",
    "draw": "BFED",
    "away": "BFEA",
}

# Over/Under 2.5 sütun pattern'leri
# Format: {prefix}>2.5, {prefix}<2.5
ODDS_OU25_PREFIXES: dict[str, str] = {
    "B365": "B365",
    "P": "PS",  # Pinnacle OU prefix farklı
}

# Asian Handicap sütun pattern'leri
# AHh = Handicap değeri
# Format: {prefix}AHH = Home AH, {prefix}AHA = Away AH
ODDS_AH_PREFIXES: dict[str, str] = {
    "B365": "B365",
    "P": "PS",  # Pinnacle AH prefix farklı
}

# Market aggregate sütunları
# Modern format (2010+ sezonlar)
MARKET_AGGREGATE_COLUMNS = {
    "1X2": {
        "max_h": "MaxH",
        "max_d": "MaxD",
        "max_a": "MaxA",
        "avg_h": "AvgH",
        "avg_d": "AvgD",
        "avg_a": "AvgA",
        # Kapanış
        "max_ch": "MaxCH",
        "max_cd": "MaxCD",
        "max_ca": "MaxCA",
        "avg_ch": "AvgCH",
        "avg_cd": "AvgCD",
        "avg_ca": "AvgCA",
    },
    "OU25": {
        "max_over": "Max>2.5",
        "max_under": "Max<2.5",
        "avg_over": "Avg>2.5",
        "avg_under": "Avg<2.5",
        # Kapanış
        "max_c_over": "MaxC>2.5",
        "max_c_under": "MaxC<2.5",
        "avg_c_over": "AvgC>2.5",
        "avg_c_under": "AvgC<2.5",
    },
    "AH": {
        "handicap": "AHh",
        "max_h": "MaxAHH",
        "max_a": "MaxAHA",
        "avg_h": "AvgAHH",
        "avg_a": "AvgAHA",
        # Kapanış
        "max_ch": "MaxCAHH",
        "max_ca": "MaxCAHA",
        "avg_ch": "AvgCAHH",
        "avg_ca": "AvgCAHA",
    },
}

# BetBrain (Bb) eski format aggregate sütunları (2005-2018 arası)
BETBRAIN_AGGREGATE_COLUMNS = {
    "1X2": {
        "num_bookmakers": "Bb1X2",
        "max_h": "BbMxH",
        "max_d": "BbMxD",
        "max_a": "BbMxA",
        "avg_h": "BbAvH",
        "avg_d": "BbAvD",
        "avg_a": "BbAvA",
    },
    "OU25": {
        "num_bookmakers": "BbOU",
        "max_over": "BbMx>2.5",
        "max_under": "BbMx<2.5",
        "avg_over": "BbAv>2.5",
        "avg_under": "BbAv<2.5",
    },
    "AH": {
        "num_bookmakers": "BbAH",
        "handicap": "BbAHh",
        "max_h": "BbMxAHH",
        "max_a": "BbMxAHA",
        "avg_h": "BbAvAHH",
        "avg_a": "BbAvAHA",
    },
}

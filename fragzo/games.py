"""
Каталог игр для бота Fragzo.
Структура: платформа -> категория -> список игр.
Мультивыбор (выбор нескольких игр) УБРАН — теперь выбор ОДНОЙ игры.
Игры, которые есть и в PC, и в Mobile, отмечены соответствующим платформам.
"""

import json
from typing import List, Dict, Optional, Any

# ── Жанры (категории) ────────────────────────────────────────────────────
CATEGORIES = [
    "shooter",           # Шутеры
    "moba",              # MOBA
    "battle_royale",     # Battle Royale
    "coop",              # Кооператив / PvE
    "strategy",          # Стратегии
    "rpg",               # RPG / MMORPG
    "sandbox",           # Песочницы / Survival
    "sports",            # Спорт / Гоночные
    "fighting",          # Файтинги
    "card",              # Карточные / Автобатлеры
    "party",             # Party / Казуальные
    "horror",            # Хорроры
    "other",             # Другое (ручной ввод)
]

# Русские названия категорий
CATEGORY_NAMES = {
    "shooter": "🔫 Шутеры (FPS/TPS)",
    "moba": "⚔️ MOBA",
    "battle_royale": "🏴‍☠️ Battle Royale",
    "coop": "🤝 Кооператив / PvE",
    "strategy": "🧠 Стратегии",
    "rpg": "🎭 RPG / MMORPG",
    "sandbox": "🏗️ Песочницы / Survival",
    "sports": "⚽ Спорт / Гоночные",
    "fighting": "🥊 Файтинги",
    "card": "🃏 Карточные / Автобатлеры",
    "party": "🎉 Party / Казуальные",
    "horror": "👻 Хорроры",
    "other": "➕ Другое (ввести вручную)",
}

# ── Языки общения ──────────────────────────────────────────────────────
LANGUAGES = [
    "Русский",
    "English",
    "Українська",
    "Polski",
    "Deutsch",
    "Français",
    "Español",
    "Italiano",
    "Türkçe",
    "中文",
    "日本語",
]

# ── Время игры ──────────────────────────────────────────────────────────
TIMES = [
    "Утро (6-12)",
    "День (12-18)",
    "Вечер (18-24)",
    "Ночь (0-6)",
]

# ── Микрофон ─────────────────────────────────────────────────────────────
MICROPHONE = ["Да", "Нет"]

# ── Платформы ────────────────────────────────────────────────────────────
PLATFORMS = ["PC", "Mobile", "Консоль (PlayStation/Xbox)"]

PLATFORM_KEYS = {
    "PC": "pc",
    "Mobile": "mobile",
    "Консоль (PlayStation/Xbox)": "console",
}

# ── ИГРЫ ПО ПЛАТФОРМАМ И КАТЕГОРИЯМ ────────────────────────────────────
# Списки игр — теперь это просто имена игр без сложной структуры мультивыбора
# Кроссплатформенные игры присутствуют в соответствующих платформах

GAMES = {
    "pc": {
        "shooter": [
            "Counter-Strike 2",
            "Valorant",
            "Apex Legends",
            "Call of Duty: Warzone",
            "Call of Duty: Modern Warfare III",
            "Overwatch 2",
            "Rainbow Six Siege",
            "Team Fortress 2",
            "Destiny 2",
            "Escape from Tarkov",
            "Battlefield 2042",
            "Halo Infinite",
            "Splitgate",
            "Paladins",
            "Enlisted",
            "Warface",
            "Crossfire",
            "Kovaak's",
            "Aim Lab",
            "Quake Champions",
        ],
        "moba": [
            "League of Legends",
            "Dota 2",
            "Heroes of the Storm",
            "Smite",
            "Strife",
            "Prime World",
        ],
        "battle_royale": [
            "Fortnite",
            "PUBG: BATTLEGROUNDS",
            "Apex Legends",
            "Call of Duty: Warzone",
            "Fall Guys",
            "Super Animal Royale",
            "Z1 Battle Royale",
            "Farlight 84",
            "Bloodhunt",
            "Naraka: Bladepoint",
        ],
        "coop": [
            "Deep Rock Galactic",
            "Left 4 Dead 2",
            "Payday 2",
            "Payday 3",
            "Monster Hunter World",
            "Monster Hunter Rise",
            "Destiny 2",
            "Warframe",
            "The Division 2",
            "Back 4 Blood",
            "GTFO",
            "Vermintide 2",
            "Darktide",
            "Helldivers 2",
            "Remnant 2",
            "Risk of Rain 2",
            "Gunfire Reborn",
            "Deep Rock Galactic: Survivor",
        ],
        "strategy": [
            "Age of Empires IV",
            "Age of Empires II: DE",
            "Company of Heroes 3",
            "Company of Heroes 2",
            "Total War: Warhammer III",
            "Total War: Warhammer II",
            "Crusader Kings III",
            "Europa Universalis IV",
            "Stellaris",
            "Hearts of Iron IV",
            "Civilization VI",
            "Cities: Skylines II",
            "Cities: Skylines",
            "They Are Billions",
            "Frostpunk",
            "Northgard",
            "Warhammer 40,000: Dawn of War III",
            "StarCraft II",
            "Company of Heroes",
        ],
        "rpg": [
            "Elden Ring",
            "Baldur's Gate 3",
            "The Witcher 3: Wild Hunt",
            "Cyberpunk 2077",
            "Divinity: Original Sin 2",
            "Diablo IV",
            "Diablo III",
            "Path of Exile",
            "Path of Exile 2",
            "Grim Dawn",
            "Last Epoch",
            "World of Warcraft",
            "Final Fantasy XIV",
            "Guild Wars 2",
            "The Elder Scrolls Online",
            "New World",
            "Lost Ark",
            "Tarisland",
            "Throne and Liberty",
            "Genshin Impact",
            "Honkai: Star Rail",
            "Zenless Zone Zero",
            "Wuthering Waves",
            "Tower of Fantasy",
            "NieR: Automata",
            "Persona 5 Royal",
            "Dragon's Dogma 2",
            "Kingdom Come: Deliverance II",
        ],
        "sandbox": [
            "Minecraft",
            "Terraria",
            "No Man's Sky",
            "SCUM",
            "DayZ",
            "Rust",
            "The Forest",
            "Sons of the Forest",
            "Valheim",
            "7 Days to Die",
            "Subnautica",
            "Subnautica: Below Zero",
            "Grounded",
            "Enshrouded",
            "Palworld",
            "V Rising",
            "Core Keeper",
            "Astroneer",
            "Raft",
            "Green Hell",
        ],
        "sports": [
            "Rocket League",
            "FIFA 24 / EA Sports FC 24",
            "FIFA 23",
            "NBA 2K24",
            "NBA 2K23",
            "eFootball 2024",
            "F1 24",
            "F1 23",
            "Forza Horizon 5",
            "Forza Motorsport",
            "Assetto Corsa Competizione",
            "iRacing",
            "Trackmania",
            "Turbo Golf Racing",
            "Roller Champions",
        ],
        "fighting": [
            "Street Fighter 6",
            "Tekken 8",
            "Mortal Kombat 1",
            "Guilty Gear Strive",
            "Dragon Ball FighterZ",
            "Melty Blood: Actress Again Current Code",
            "Under Night In-Birth II Sys:Celes",
            "BlazBlue: Central Fiction",
            "Skullgirls 2nd Encore",
            "Them's Fightin' Herds",
        ],
        "card": [
            "Hearthstone",
            "Legends of Runeterra",
            "Magic: The Gathering Arena",
            "Marvel Snap",
            "Slay the Spire",
            "Inscryption",
            "Balatro",
            "Gwent: The Witcher Card Game",
            "Eternal Card Game",
            "Shadowverse",
        ],
        "party": [
            "Among Us",
            "Fall Guys",
            "Jackbox Party Pack",
            "Gang Beasts",
            "Party Animals",
            "Ultimate Chicken Horse",
            "Move or Die",
            "SpeedRunners",
            "Stick Fight: The Game",
            "Pummel Party",
            "Goose Goose Duck",
            "Secret Hitler",
            "Town of Salem",
            "Werewolf Online",
        ],
        "horror": [
            "Phasmophobia",
            "Lethal Company",
            "Dead by Daylight",
            "Friday the 13th: The Game",
            "Propnight",
            "Identity V",
            "White Noise 2",
            "Deceit",
            "In Silence",
            "Forewarned",
            "Devour",
            "The Ghost",
            "Pacify",
            "Dread Hunger",
        ],
        "other": [],
    },
    "mobile": {
        "shooter": [
            "Call of Duty: Mobile",
            "PUBG Mobile",
            "Free Fire",
            "Free Fire MAX",
            "Critical Ops",
            "Modern Combat 5",
            "Standoff 2",
            "Bullet Echo",
            "Blood Strike",
            "Farlight 84",
            "Battle Prime",
            "Cover Fire",
            "Sniper 3D",
            "Hitman Sniper",
            "Dead Trigger 2",
            "Into the Dead 2",
        ],
        "moba": [
            "Mobile Legends: Bang Bang",
            "Arena of Valor",
            "League of Legends: Wild Rift",
            "Pokémon UNITE",
            "Heroes Evolved",
            "Vainglory",
        ],
        "battle_royale": [
            "Fortnite",
            "PUBG Mobile",
            "Free Fire",
            "Free Fire MAX",
            "Standoff 2",
            "Stumble Guys",
            "Brawlhalla",
            "Royale API",
        ],
        "coop": [
            "Minecraft",
            "Terraria",
            "Don't Starve Together",
            "Deep Rock Galactic",
            "Left 4 Dead 2",
            "Payday 2",
            "Payday 3",
            "Destiny 2",
            "Warframe",
            "Back 4 Blood",
            "Vermintide 2",
            "Deep Rock Galactic: Survivor",
        ],
        "strategy": [
            "Clash Royale",
            "Clash of Clans",
            "Board Kings",
            "Royal Match",
        ],
        "rpg": [
            "Genshin Impact",
            "Honkai: Star Rail",
            "Arknights",
            "Blue Archive",
            "Princess Connect! Re:Dive",
            "AFK Arena",
            "AFK Journey",
        ],
        "sandbox": [
            "Minecraft",
            "Terraria",
            "No Man's Sky",
        ],
        "sports": [
            "PES 2024",
            "eFootball 2024",
            "FIFA 24",
            "NBA Live Mobile",
        ],
        "fighting": [
            "Brawl Stars",
            "EA Sports FC Mobile",
        ],
        "card": [
            "Clash Royale",
            "Artifact",
            "Gwent: The Witcher Card Game",
        ],
        "party": [
            "Among Us",
            "Fall Guys",
            "Brawl Stars",
        ],
        "horror": [
            "Identity V",
            "Phasmophobia",
        ],
        "other": [],
    },
    "console": {
        "shooter": [
            "Call of Duty: Modern Warfare II",
            "Call of Duty: Modern Warfare III",
            "Call of Duty: Warzone",
            "Halo Infinite",
            "Battlefield 2042",
            "Overwatch 2",
            "Apex Legends",
            "Fortnite",
        ],
        "moba": [],
        "battle_royale": [
            "Fortnite",
            "Apex Legends",
            "PUBG: BATTLEGROUNDS",
        ],
        "coop": [
            "Deep Rock Galactic",
            "Left 4 Dead 2",
            "Payday 2",
            "Overcooked! 2",
            "Destiny 2",
            "Warframe",
        ],
        "strategy": [],
        "rpg": [],
        "sandbox": [
            "Minecraft",
            "Terraria",
        ],
        "sports": [
            "Rocket League",
            "FIFA 24 / EA Sports FC 24",
        ],
        "fighting": [
            "Street Fighter 6",
            "Tekken 8",
            "Mortal Kombat 1",
        ],
        "card": [],
        "party": [
            "Among Us",
            "Fall Guys",
        ],
        "horror": [
            "Phasmophobia",
        ],
        "other": [],
    },
}

# ── Поиск игры по имени (alias search) ──────────────────────────────────
# Словарь сокращений и популярных названий игр
GAME_ALIASES = {
    # CS2 и аналоги
    "cs2": "Counter-Strike 2",
    "cs": "Counter-Strike 2",
    "cs:go": "Counter-Strike 2",
    "counter-strike 2": "Counter-Strike 2",
    "counter-strike": "Counter-Strike 2",
    "val": "Valorant",
    "valorant": "Valorant",
    # Dota 2
    "dota": "Dota 2",
    "dota2": "Dota 2",
    # League of Legends
    "lol": "League of Legends",
    "league": "League of Legends",
    # Overwatch
    "ow": "Overwatch 2",
    "ow2": "Overwatch 2",
    # Apex
    "apex": "Apex Legends",
    # Tarkov
    "tarkov": "Escape from Tarkov",
    # Fortnite
    "fn": "Fortnite",
    "fortnite": "Fortnite",
    # Minecraft
    "mc": "Minecraft",
    "minecraft": "Minecraft",
    # Genshin
    "genshin": "Genshin Impact",
    # HSR
    "hsr": "Honkai: Star Rail",
    "star rail": "Honkai: Star Rail",
    # Warframe
    "warframe": "Warframe",
    # R6
    "r6": "Rainbow Six Siege",
    "r6s": "Rainbow Six Siege",
    # Rocket League
    "rl": "Rocket League",
    "rocket league": "Rocket League",
    # Mobile Legends
    "ml": "Mobile Legends: Bang Bang",
    "mlbb": "Mobile Legends: Bang Bang",
    # Clash Royale
    "cr": "Clash Royale",
    "clash royale": "Clash Royale",
    # Brawl Stars
    "bs": "Brawl Stars",
    "brawl stars": "Brawl Stars",
    # Free Fire
    "ff": "Free Fire",
    "free fire": "Free Fire",
    # Among Us
    "au": "Among Us",
    "among us": "Among Us",
    # Fall Guys
    "fg": "Fall Guys",
    "fall guys": "Fall Guys",
    # CoD Mobile
    "codm": "Call of Duty: Mobile",
    # Standoff 2
    "standoff": "Standoff 2",
    "standoff 2": "Standoff 2",
}

# Обратный поиск: найти игру по alias
def search_game(alias: str) -> Optional[str]:
    """Найти игру по её алиасу (сокращению). Возвращает точное имя игры или None."""
    alias_lower = alias.lower().strip()
    if alias_lower in GAME_ALIASES:
        return GAME_ALIASES[alias_lower]
    # Прямой поиск в списках игр
    for platform_games in GAMES.values():
        for category_games in platform_games.values():
            for game in category_games:
                if game.lower() == alias_lower:
                    return game
    return None


# ── Получение игр по платформе и категории ──────────────────────────────
def get_games_by_category(platform: str, category: str) -> List[str]:
    """Получить список игр для заданной платформы и категории."""
    platform_key = PLATFORM_KEYS.get(platform, "pc")
    games = GAMES.get(platform_key, {}).get(category, [])
    return games


def get_categories_for_platform(platform: str) -> List[str]:
    """Получить список категорий для платформы."""
    platform_key = PLATFORM_KEYS.get(platform, "pc")
    categories = list(GAMES.get(platform_key, {}).keys())
    return categories


def get_categories() -> List[str]:
    """Получить список всех категорий (для обратной совместимости)."""
    return CATEGORIES


def get_category_name(key: str) -> str:
    """Получить русское название категории по ключу."""
    return CATEGORY_NAMES.get(key, key)


def get_all_games_flat(platform: str = None) -> Dict[str, List[str]]:
    """Получить все игры, плоски flat. Если указана платформа — только её."""
    result = {}
    platforms_to_check = [platform] if platform else list(GAMES.keys())
    for plat in platforms_to_check:
        plat_key = PLATFORM_KEYS.get(plat, "pc")
        for category, games in GAMES.get(plat, {}).items():
            if category not in result:
                result[category] = []
            result[category].extend(games)
    return result


# ── Получение рангов для игры ───────────────────────────────────────────
RANKS = {
    "cs2": [
        "Silver I",
        "Silver II",
        "Silver III",
        "Silver IV",
        "Silver Elite",
        "Silver Elite Master",
        "Gold Nova I",
        "Gold Nova II",
        "Gold Nova III",
        "Gold Nova Master",
        "Master Guardian I",
        "Master Guardian II",
        "Master Guardian Elite",
        "Distinguished Master Guardian",
        "Legendary Eagle",
        "Legendary Eagle Master",
        "Supreme Master First Class",
        "The Global Elite",
    ],
    "cs2_premier": [
        "0–999 (Серебро 1)",
        "1000–1999 (Серебро 2)",
        "2000–2999 (Серебро 3)",
        "3000–3999 (Серебро 4)",
        "4000–4999 (Серебро Элит)",
        "5000–5999 (Серебро Мастер)",
        "6000–6999 (Золото Нова 1)",
        "7000–7999 (Золото Нова 2)",
        "8000–8999 (Золото Нова 3)",
        "9000–9999 (Золото Нова Мастер)",
        "10000–10999 (Мастер Гардиан 1)",
        "11000–11999 (Мастер Гардиан 2)",
        "12000–12999 (Мастер Гардиан Элит)",
        "13000–13999 (DMG)",
        "14000–14999 (Legendary Eagle)",
        "15000–15999 (Legendary Eagle Master)",
        "16000–16999 (Supreme Master)",
        "17000–17999 (Supreme Master 2)",
        "18000–19999 (Global Elite)",
        "20000–24999 (Top 25000)",
        "25000–29999 (Top 10000)",
        "30000+ (Top 1000)",
    ],
    "cs2_faceit": [
        "Level 1 (Новичок)",
        "Level 2 (Новичок+)",
        "Level 3 (Новичок++)",
        "Level 4 (Средний)",
        "Level 5 (Средний+)",
        "Level 6 (Продвинутый)",
        "Level 7 (Продвинутый+)",
        "Level 8 (Эксперт)",
        "Level 9 (Эксперт+)",
        "Level 10 (Мастер/Про)",
    ],
    "dota2": [
        "Herald",
        "Guardian",
        "Crusader",
        "Archon",
        "Legend",
        "Ancient",
        "Divine",
        "Immortal",
    ],
    "valorant": [
        "Iron",
        "Bronze",
        "Silver",
        "Gold",
        "Platinum",
        "Diamond",
        "Immortal",
        "Radiant",
    ],
    "league": [
        "Iron",
        "Bronze",
        "Silver",
        "Gold",
        "Platinum",
        "Diamond",
        "Master",
        "Grandmaster",
        "Challenger",
    ],
    "overwatch": [
        "Bronze",
        "Silver",
        "Gold",
        "Platinum",
        "Diamond",
        "Master",
        "Grandmaster",
        "Top 500",
    ],
    "apex": [
        "Bronze",
        "Silver",
        "Gold",
        "Platinum",
        "Diamond",
        "Masters",
        "Predator",
    ],
    "tarkov": [
        "Level 1",
        "Level 2",
        "Level 3",
        "Level 4",
        "Level 5",
        "Level 6",
        "Level 7",
        "Level 8",
        "Level 9",
        "Level 10",
        "Level 11",
        "Level 12",
        "Level 13",
        "Level 14",
        "Level 15",
        "Level 16",
        "Level 17",
        "Level 18",
        "Level 19",
        "Level 20",
        "Level 21",
        "Level 22",
        "Level 23",
        "Level 24",
        "Level 25",
        "Level 26",
        "Level 27",
        "Level 28",
        "Level 29",
        "Level 30",
        "Level 31",
        "Level 32",
        "Level 33",
        "Level 34",
        "Level 35",
        "Level 36",
        "Level 37",
        "Level 38",
        "Level 39",
        "Level 40",
        "Level 41",
        "Level 42",
        "Level 43",
        "Level 44",
        "Level 45",
        "Level 46",
        "Level 47",
        "Level 48",
        "Level 49",
        "Level 50",
        "Level 51",
        "Level 52",
        "Level 53",
        "Level 54",
        "Level 55",
        "PMC Level 51+",
    ],
    "r6": [
        "Copper",
        "Bronze",
        "Silver",
        "Gold",
        "Platinum",
        "Operator",
        "Champion",
    ],
    "fortnite": [
        "Bronze",
        "Silver",
        "Gold",
        "Platinum",
        "Diamond",
        "Elite",
        "Elite Agent",
        "Champion",
        "Unreal",
    ],
    "cod": [
        "Bronze",
        "Silver",
        "Gold",
        "Elite",
        "Master",
        "Prestige",
        "Iridescent",
    ],
    "mobile_legends": [
        "Warrior",
        "Noble",
        "Master",
        "Grandmaster",
        "Epic",
        "Mythic",
        "Mythic Glory",
    ],
    "free_fire": [
        "Bronze",
        "Silver",
        "Gold",
        "Platinum",
        "Diamond",
        "Grandmaster",
    ],
    "brawl_stars": [
        "Bronze",
        "Silver",
        "Gold",
        "Power 50",
        "Power 55",
        "Power 60",
        "Power 65",
        "Power 70",
        "Legendary",
    ],
    "clash_royale": [
        "Bronze",
        "Silver",
        "Gold",
        "Jade",
        "Sapphire",
        "Crystal",
        "Championship",
        "Ultimate Champion",
    ],
    "genshin": [
        "AR 1–5",
        "AR 6–10",
        "AR 11–15",
        "AR 16–20",
        "AR 21–25",
        "AR 26–30",
        "AR 31–35",
        "AR 36–40",
        "AR 41–45",
        "AR 46–50",
        "AR 51–55",
        "AR 56–60",
    ],
    "hsr": [
        "Equilibrium 1",
        "Equilibrium 2",
        "Equilibrium 3",
        "Equilibrium 4",
        "Equilibrium 5",
        "Equilibrium 6",
    ],
    "other": ["Новичок", "Интерmediate", "Мастер", "Про"],
}

# ── Общие ранги (используются, если игра не в списке) ─────────────────
COMMON_RANKS = ["Новичок", "Интерmediate", "Мастер", "Про"]


# ── Функция валидации ника ──────────────────────────────────────────────
def validate_nickname(nick: str) -> bool:
    """Валидация ника: 2-30 символов, без @, http, t.me, +, tg://"""
    if not nick or len(nick) < 2 or len(nick) > 30:
        return False
    if "@" in nick or "http" in nick.lower() or "t.me" in nick.lower():
        return False
    if "+" in nick or "tg://" in nick.lower():
        return False
    return True


# ── Функция получения рангов для игры ───────────────────────────────────
def get_ranks_for_game(game: str) -> List[str]:
    """Получить список рангов для конкретной игры."""
    # Маппинг игры на ключ рангов
    game_key_map = {
        "Counter-Strike 2": "cs2",
        "Counter-Strike 2 (Competitive)": "cs2",
        "Counter-Strike 2 (Premier)": "cs2_premier",
        "Counter-Strike 2 (FACEIT)": "cs2_faceit",
        "Dota 2": "dota2",
        "Valorant": "valorant",
        "League of Legends": "league",
        "Overwatch 2": "overwatch",
        "Apex Legends": "apex",
        "Escape from Tarkov": "tarkov",
        "Rainbow Six Siege": "r6",
        "Fortnite": "fortnite",
        "Call of Duty: Warzone": "cod",
        "Call of Duty: Modern Warfare III": "cod",
        "Mobile Legends: Bang Bang": "mobile_legends",
        "Free Fire": "free_fire",
        "Brawl Stars": "brawl_stars",
        "Clash Royale": "clash_royale",
        "Genshin Impact": "genshin",
        "Honkai: Star Rail": "hsr",
    }

    rank_key = game_key_map.get(game, "other")
    return RANKS.get(rank_key, COMMON_RANKS)


# ── Функция валидации "о себе" ──────────────────────────────────────────
def validate_about(text: str) -> bool:
    """Валидация поля 'о себе': макс 150 символов, без спам-слов"""
    if not text or len(text) > 150:
        return False
    bad_words = ["спам", "реклама", "развод", "обман", "мошенник"]
    text_lower = text.lower()
    for word in bad_words:
        if word in text_lower:
            return False
    return True
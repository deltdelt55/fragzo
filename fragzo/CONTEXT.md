# FRAGZO BOT — ПОЛНЫЙ КОНТЕКСТ (для следующей сессии)

> **Скопируй этот файл и скинь мне в новом чате** — я восстановлю весь контекст.

---

## 🎯 СУТЬ ПРОЕКТА

**Telegram-бот Fragzo** — поиск тиммейтов для игр.
- С нуля на **aiogram 3.x** + **SQLite** + **FSM**
- Инлайн-кнопки везде, меню с кнопкой «Отмена»
- Мультивыбор: игры (до 5), языки, время игры
- **Платформа → Категория → Игры → Ранг → Микрофон → Языки → Время → About**
- VIP через Telegram Stars (4 тарифа), репутация, админка, бэкапы, ежедневные напоминания
- RU/EN интерфейс

---

## 📁 СТРУКТУРА ФАЙЛОВ

```
C:\Users\User\OneDrive\Desktop\claude\fragzo\
├── bot.py          # Основной бот (~900 строк)
├── config.py       # Конфиг (токен, админы, лимиты, VIP цены)
├── games.py        # Каталог игр (3 платформы × 13 категорий × 20-30 игр)
├── security.py     # Rate limit (30/60с), админ-проверка, валидация, санитизация
├── payments.py     # Telegram Stars верификация, дедупликация чеков
├── backups.py      # Автобэкапы SQLite с ротацией (макс 10)
├── migrate_db.py   # Миграция БД (добавил cs2_mode)
├── data/
│   └── teammates.db
└── backups/
```

---

## 🗄️ БАЗА ДАННЫХ (SQLite)

**Таблицы:**
- `users` — user_id, username, vip_until, rating, complaints, is_hidden, daily_счётчики, referral_count
- `profiles` — user_id, platform, games(JSON), rank, **cs2_mode**, microphone, language(JSON), time(JSON), about, updated_at
- `ads` — id, user_id, game, platform, rank, time, message, created_at, expires_at (24ч), is_active
- `game_history` — для рекомендаций
- `vip_transactions` — история покупок
- `payment_receipts` — дедуп чеков

**Пути:** `data/teammates.db`, бэкапы в `data/backups/teammates_YYYYMMDD_HHMMSS.db`

---

## ⚙️ КОНФИГ (config.py)

```python
BOT_TOKEN = "9267878329:AAGARdPVfy5SEnrB76Efc_F0fS3LbNBxVcc"
ADMIN_IDS = []  # твой ID сюда
VIP_PRICES = {"1": 9, "7": 19, "30": 34, "90": 59}  # звёзды:дни
MAX_GAMES = 5
MAX_ABOUT = 150
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_MAX_ACTIONS = 30
```

---

## 🎮 ИГРЫ (games.py) — ГЛАВНОЕ

### Платформы (3):
- `PC` → ключ `pc`
- `Mobile` → ключ `mobile`
- `Консоль (PlayStation/Xbox)` → ключ `console`

### Категории (13):
```
shooter, moba, battle_royale, coop, strategy,
rpg, sandbox, sports, fighting, card, party, horror, other
```

### Кроссплатформенные игры (есть и в PC, и в Mobile, и в Console):
Minecraft, Fortnite, Roblox, Among Us, Fall Guys, CoD Warzone, Apex, PUBG, Free Fire, Genshin, HSR, Destiny 2, Warframe, Rocket League, Brawlhalla, Diablo IV/III, PoE, Terraria, No Man's Sky, Subnautica, The Forest, Sons of the Forest, Valheim, Raft, Grounded, Deep Rock, MH World/Rise, Back 4 Blood, Helldivers 2, Remnant 2, Risk of Rain 2, Gunfire Reborn, SF6, Tekken 8, MK1, GGST, DBFZ, Smash, MultiVersus, Brawl Stars, Clash Royale/Clans, AFK Journey/Arena, Raid, Summoners War, Epic Seven, Guardian Tales, HI3, PGR, Arknights, Blue Archive, Girls' Frontline, Azur Lane, Phasmophobia, Lethal Company, DBD, Identity V, Devour, The Ghost, Pacify, Dread Hunger

### Поиск по алиасам (GAME_ALIASES):
`cs2`, `cs:go`, `cs` → Counter-Strike 2
`dota`, `dota2` → Dota 2
`val`, `valorant` → Valorant
`lol`, `league` → League of Legends
`ow`, `ow2` → Overwatch 2
`apex` → Apex Legends
`pubg` → PUBG: BATTLEGROUNDS
`fn`, `fortnite` → Fortnite
`mc`, `minecraft` → Minecraft
`genshin` → Genshin Impact
`hsr`, `honkai`, `star rail` → Honkai: Star Rail
`warframe` → Warframe
`destiny`, `destiny 2` → Destiny 2
`r6`, `r6s` → Rainbow Six Siege
`rl` → Rocket League
`roblox` → Roblox
`among us`, `amongus` → Among Us
`fall guys`, `fallguys` → Fall Guys
`warzone`, `cod warzone` → Call of Duty: Warzone
`cod mobile`, `codm` → Call of Duty: Mobile
`ff`, `free fire` → Free Fire
`mlbb`, `mobile legends` → Mobile Legends: Bang Bang
`pubg mobile` → PUBG Mobile
`standoff`, `standoff 2` → Standoff 2
`brawl stars`, `brawlstars` → Brawl Stars
`cr`, `clash royale` → Clash Royale
`coc`, `clash of clans` → Clash of Clans
...и 100+ других

---

## 🏆 РАНГИ — CS2 РАЗДЕЛЁН НА 3 РЕЖИМА

### 1. Competitive (классика) — ключ `cs2` / `counter_strike_2`
Silver I → Silver Elite Master → Gold Nova I → Gold Nova Master → Master Guardian I → Master Guardian Elite → Distinguished Master Guardian → Legendary Eagle → Legendary Eagle Master → Supreme Master First Class → **The Global Elite** (18 рангов)

### 2. Premier (рейтинг 0–30000+) — ключ `cs2_premier` / `counter_strike_2_premier`
```
0–999, 1000–1999, 2000–2999, 3000–3999, 4000–4999, 5000–5999,
6000–6999, 7000–7999, 8000–8999, 9000–9999, 10000–10999,
11000–11999, 12000–12999, 13000–13999, 14000–14999, 15000–15999,
16000–16999, 17000–17999, 18000–19999, 20000–24999, 25000–29999, 30000+
```
(23 диапазона с подписями: Серебро/Золото/Мастер/ДМГ/Легенда/Верховный/Глобал/Топ)

### 3. FACEIT (уровни 1–10) — ключ `cs2_faceit` / `counter_strike_2_faceit`
Уровень 1 (Новичок) → Уровень 5 (Средний) → Уровень 10 (Элита) → Уровень 10 (Мастер/Про) (11 уровней)

### Остальные игры — свои ранговые системы:
Dota 2 (Herald–Immortal), Valorant (Iron–Radiant), LoL (Iron–Challenger), OW2 (Bronze–Top500), Apex (Bronze–Predator), PUBG (Bronze–Conqueror), RL (Bronze–SSL), Tarkov (Level 1-10 → 51+), R6 (Copper–Champion), Fortnite (Bronze–Unreal), CoD (Bronze–Iridescent), Mobile Legends (Warrior–Mythic Glory), Free Fire (Bronze–Grandmaster), Brawl Stars (Bronze–Legendary), Clash Royale (Bronze–Ultimate Champion), Genshin (AR 1-20 → AR 56-60), HSR (Equilibrium 1–6), неизвестные → COMMON_RANKS (Новичок–Мастер)

---

## 🔄 FSM СОСТОЯНИЯ (Form в bot.py)

```python
choosing_language      # Ru/En при старте
choosing_platform      # PC / Mobile / Console
choosing_category      # 13 категорий для платформы
choosing_games         # МУЛЬТИвыбор (чекмарки ✅), макс 5
choosing_rank          # Ранги для первой выбранной игры
choosing_microphone    # Да / Нет
choosing_languages     # МУЛЬТИвыбор (11 языков)
choosing_times         # МУЛЬТИвыбор (Утро/День/Вечер/Ночь)
choosing_about         # Текст до 150 символов
creating_ad            # Объявление «Ищу команду» (24ч)
editing_profile        # Редактирование
choosing_vip           # Покупка VIP
confirming_delete      # Подтверждение удаления профиля
```

**Спец-логика для CS2:** после выбора игр → если первая игра = CS2 → показывается подменю режимов (Competitive / Premier / FACEIT) → потом ранги для выбранного режима.

---

## ⌨️ КЛАВИАТУРЫ (bot.py)

### Префиксы callback_data:
- `lang:` — выбор языка интерфейса (Ru/En)
- `platform:` — PC / Mobile / Console
- `category:` — категория игр (с эмодзи)
- `game_toggle:` — мультивыбор игр (добавляет/убирает ✅)
- `games_done` / `games_back` — готово/назад
- `cs2_mode:` — competitive / premier / faceit
- `rank:` — выбор ранга (или `rank:custom` для ручного ввода)
- `micro:` — Да / Нет
- `lang_toggle:` — мультивыбор языков
- `langs_done` — готово с языками
- `time_toggle:` — мультивыбор времени
- `times_done` — готово со временем
- `menu:` — главное меню (👤 Профиль, 🔍 Найти напарника, 📢 Объявления, ⭐ VIP, 💬 Поддержка)
- `profile_action:` — ✏️ Редактировать / 🗑 Удалить / ↩️ Назад
- `confirm_delete:` — ✅ Да, удалить / ❌ Нет, оставить
- `ads_action:` — ➕ Создать / 🗑 Удалить мои / ↩️ Назад
- `del_ad:` — удалить конкретное объявление
- `vip_action:` — 💳 Купить VIP / ↩️ Назад
- `vip_buy:` — тарифы 9⭐/1д, 19⭐/7д, 34⭐/30д, 59⭐/90д
- `cancel:` — Отмена (универсальная)
- `admin:` — 💾 Бэкап / 📄 Инфо о БД / ↩️ Назад

### Важно: кнопки меню имеют эмодзи в тексте
```python
make_keyboard("menu", "👤 Профиль", "🔍 Найти напарника", "📢 Объявления", "⭐ VIP", "💬 Поддержка")
```
Хендлер `menu_callback` парсит **полный текст с эмодзи** (`"👤 Профиль"`, не `"Профиль"`).

---

## 🛡️ БЕЗОПАСНОСТЬ (security.py)

- **Rate limit**: 30 действий / 60 сек на пользователя (декоратор `@rate_limit`)
- **Admin check**: `is_admin(user_id)` + декоратор `@require_admin`
- **Sanitize**: обрезка до max_length, удаление `\x00`
- **Validate nickname**: 2-30 символов, нет @, http, t.me, +, tg://
- **Validate about**: макс 150 символов, стоп-слова (спам, реклама, развод, обман, мошенник)
- **Suspicious user**: боты блокируются
- **Logging**: подозрительная активность в логгер

---

## 💳 ПЛАТЕЖИ (payments.py)

- `verify_payment_receipt(receipt, user_id, amount)` — проверка суммы, юзера, описания (должно содержать user_id)
- `calculate_vip_days(amount)` — маппинг 9→1, 19→7, 34→30, 59→90
- `is_vip_expired(vip_until)` / `get_vip_remaining_days(vip_until)`
- **Дедуп чеков**: `is_receipt_processed(receipt_id)` / `mark_receipt_processed(receipt_id)` — в памяти (set, макс 1000)

---

## 💾 БЭКАПЫ (backups.py)

- `create_backup()` → `data/backups/teammates_YYYYMMDD_HHMMSS.db`
- Ротация: хранит **MAX_BACKUPS=10** последних
- `restore_backup(filename)` — восстановление
- `list_backups()` — список файлов
- Админ вызывает `/backup` — бот шлёт файл документа

---

## 🤖 ЗАПУСК

```powershell
cd C:\Users\User\OneDrive\Desktop\claude\fragzo; python bot.py
```
- Остановить: `Ctrl+C` или закрыть окно
- Если конфликт (другой инстанс): `taskkill /F /IM python.exe` в другом окне

---

## 🐛 ИСПРАВЛЕННЫЕ БАГИ (из саммари + этого чата)

1. **Армянские апострофы в TEXT** — удалил все `'` из текстов, убрал AM локаль
2. **BOT_TOKEN = os.getenv(token)** → `os.getenv("BOT_TOKEN")`
3. **Callback routing**: все кнопки были `fragzo:` а хендлеры ждали разные префиксы → сделал `make_keyboard(prefix, *texts)` с правильными префиксами
4. **Debug handler** `@dp.callback_query()` без фильтра перехватывал все колбэки — удалил
5. **get_user() возвращал None** для новых юзеров в `/vip` → добавил `insert_user` fallback
6. **@fragzo_support парсился как Markdown** → экранировал `@fragzo\_support`
7. **save_profile() SQL mismatch** (15 плейсхолдеров vs 9 значений) → переписал на правильный UPSERT с `excluded.*`
8. **ConflictError** — несколько инстансов бота → `taskkill /F /IM python.exe`
9. **Visual flow bugs** — не те кнопки на шагах → перестроил хендлеры с правильными переходами состояний
10. **Кнопки меню не работали** — текст в кнопке `"👤 Профиль"`, а хендлер проверял `"Профиль"` → поправил сравнение на полный текст с эмодзи
11. **CS2 ранги** — добавил 3 режима (Competitive / Premier / FACEIT) с подменю выбора
12. **БД миграция** — добавил колонку `cs2_mode` в profiles через ALTER TABLE

---

## 🎨 UI/UX ПРЕДПОЧТЕНИЯ (твои)

- **Инлайн-кнопки везде**, ReplyKeyboard не используем
- **Кнопка «Отмена» / «Назад» на каждом шаге**
- **Мультивыбор с чекмарками ✅** (игры, языки, время)
- **Макс 5 игр** в профиле
- **CS2 = 3 режима** (не смешивать)
- **Много игр** (сотни, топовые по категориям)
- **Поиск по алиасам** (cs2, val, lol, mc, genshin...)
- **RU/EN** полноценно
- **Ежедневное напоминание** + промо VIP раз в день
- **VIP тарифы** в звёздах: 9/19/34/59
- **Админ только по ID** в config
- **Никаких лишних вопросов** — делай идеально с первого раза
- **Общайся от женского пола** (любимая, умница и т.д.)

---

## 📝 ЧТО ЕЩЁ МОЖНО ДОБАВИТЬ (идеи)

- [ ] Создание объявлений «Ищу команду» (Form.creating_ad — заглушка)
- [ ] Поиск напарников с фильтрами (/find)
- [ ] Лайки/реакции на профили
- [ ] История матчей и рейтинг после игры
- [ ] Реферальная система (REF_LINKS в config)
- [ ] Публикация объявлений в канал (ADS_CHANNEL)
- [ ] Веб-апп (WebApp) для удобного профиля
- [ ] Уведомления когда кто-то ищет твою игру
- [ ] Экспорт/импорт профиля

---

## 💡 ДЛЯ СЛЕДУЮЩЕЙ СЕССИИ

1. Скинь мне этот файл (`CONTEXT.md`) в начале чата
2. Я прочитаю и буду в полном контексте
3. Сразу можем продолжать: дописать объявления, поиск, веб-апп, или что захочешь

---

**Последнее обновление:** 2026-11-15
**Версия бота:** полностью рабочая, запускается, кнопки работают, CS2 режимы есть
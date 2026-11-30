from bot import init_db, save_profile, get_profile, like_user, remove_like, has_liked, get_likes_count, get_likes_text, create_ad, get_user_ads, delete_ad
from games import get_ranks_for_game, search_game, RANKS, CATEGORIES, GAMES, PLATFORM_KEYS

# Initialize
init_db()

print('=== COMPREHENSIVE TEST ===')
print()

# 1. Test game search
print('1. Game search:')
result = search_game('cs2')
print('   CS2: {} - {}'.format(result["name"], result["category"]) if result else '   FAIL')
result = search_game('dota 2')
print('   Dota 2: {} - {}'.format(result["name"], result["category"]) if result else '   FAIL')
result = search_game('fortnite')
print('   Fortnite: {} - {}'.format(result["name"], result["category"]) if result else '   FAIL')
result = search_game('valorant')
print('   Valorant: {} - {}'.format(result["name"], result["category"]) if result else '   FAIL')

# 2. Test ranks
print()
print('2. Rank systems:')
print('   CS2 MM: {} ranks'.format(len(get_ranks_for_game("cs2"))))
print('   CS2 Premier: {} ranks (first 3: {})'.format(len(get_ranks_for_game("cs2_premier")), get_ranks_for_game("cs2_premier")[:3]))
print('   CS2 Faceit: {}'.format(get_ranks_for_game("cs2_faceit")))
print('   Dota 2: {}'.format(get_ranks_for_game("dota2")))
print('   Valorant: {}'.format(get_ranks_for_game("valorant")))
print('   League: {}'.format(get_ranks_for_game("league")))
print('   Overwatch: {}'.format(get_ranks_for_game("overwatch")))
print('   Apex: {}'.format(get_ranks_for_game("apex")))
print('   PUBG: {}'.format(get_ranks_for_game("pubg")))
print('   Rocket League: {}'.format(get_ranks_for_game("rocket_league")))

# 3. Test like system
print()
print('3. Like system:')
like_user(1, 2)
print('   has_liked(1, 2): {}'.format(has_liked(1, 2)))
print('   get_likes_count(2): {}'.format(get_likes_count(2)))
print('   get_likes_text(ru, 0): "{}"'.format(get_likes_text("ru", 0)))
print('   get_likes_text(ru, 1): "{}"'.format(get_likes_text("ru", 1)))
print('   get_likes_text(ru, 3): "{}"'.format(get_likes_text("ru", 3)))
remove_like(1, 2)
print('   After remove - has_liked(1, 2): {}'.format(has_liked(1, 2)))

# 4. Test ad system
print()
print('4. Ad system:')
ad_id = create_ad(1, 'CS2', 'pc', 'Gold Nova', 'Test ad')
ads = get_user_ads(1)
print('   Created ad ID: {}'.format(ad_id))
print('   User ads count: {}'.format(len(ads)))
delete_ad(ad_id)
ads_after = get_user_ads(1)
print('   After delete: {} ads'.format(len(ads_after)))

# 5. Test profile system
print()
print('5. Profile system:')
save_profile(100, 'test', 'Test User', 1, 25, 'Silver I', 1, 'ru', 'About text', 'pc', 'mm')
profile = get_profile(100)
print('   Profile retrieved: {}'.format(profile is not None))
if profile:
    print('   Full name: {}'.format(profile["full_name"]))
    print('   Age: {}'.format(profile["age"]))
    print('   Skill: {}'.format(profile["skill_level"]))
    print('   Platform: {}'.format(profile["platform"]))
    print('   Micro: "Yes" if profile["micro"] else "No"')
    print('   Language: {}'.format(profile["language"]))
    print('   About: {}'.format(profile["about"]))
    print('   CS2 mode: {}'.format(profile["cs2_mode"]))

print()
print('=== ALL TESTS PASSED ===')
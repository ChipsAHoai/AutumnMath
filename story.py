"""Story mode: a crew travels to a far place, one problem per stop, and fights the boss at the end.

After each solved stop the player picks between two routes: a trip to a place, or an adventure on the way (a sword
fight, a ship battle, exploring an asteroid...). A route is lucky 1 time in 10 (one problem fewer);
otherwise trouble on the way, and the next problem is how the crew gets past it. A wrong answer never skips the
problem and never ends the game: the trouble gets worse and the route gets a detour stop (in the boss fight, the
boss needs one more hit). Every voyage draws its own storyline, places, crew and boss.

The look and words come from a theme module (pirates.py, space.py, heroes.py); this file is the same for all of them.
The voyage is a plain dict so it saves with the rest of the quiz.
"""
import random

import heroes
import pirates
import space
from story_art import figure_svg

THEMES = {theme.ID: theme for theme in (pirates, space, heroes)}
DEFAULT_THEME = pirates.ID

STOPS = 12        # stops before the boss; with the boss's hits that's 15 problems
BOSS_HP = 3
BOSS_MAX_HP = 5   # each miss in the boss fight adds a hit, up to this many
LUCKY = 0.1
ADVENTURE = 0.5   # how often a route is an adventure instead of a trip to a place

# Separate generator so the story never disturbs the problem generators' random numbers.
story_random = random.Random()


def get_theme(theme_id):
    return THEMES.get(theme_id, THEMES[DEFAULT_THEME])


def theme_of(voyage: dict):
    return get_theme(voyage.get("theme"))


def crew_theme(crew_id: str):
    """The theme a crew member belongs to, or None for anything else (like an emoji)."""
    return next((t for t in THEMES.values() if crew_id in t.CREW), None)


def crew_svg(crew_id: str, height: int = 64) -> str:
    theme = crew_theme(crew_id) or THEMES[DEFAULT_THEME]
    crew_id = crew_id if crew_id in theme.CREW else theme.DEFAULT_CAPTAIN
    return figure_svg(theme.crew_art(crew_id), height, theme.CREW[crew_id][0])


def villain_svg(voyage: dict, height: int = 64) -> str:
    name, _, art = theme_of(voyage).VILLAINS[voyage["boss"]]
    return figure_svg(art, height, name)


def _fill(text: str, voyage: dict, place: str = "", cast: dict = None) -> str:
    """Put the names into a story line. cast: an adventure's own names ({foe}, {ship}...), which may name the boss."""
    t = theme_of(voyage)
    names = dict(captain=t.CREW[voyage["captain"]][1], mate=t.CREW[voyage["mate"]][1],
                 friend=t.CREW[voyage["friend"]][1], boss=t.VILLAINS[voyage["boss"]][0], port=voyage["port"],
                 treasure=voyage["treasure"], island=voyage["island"], place=place)
    names.update({key: value.format(**names) for key, value in (cast or {}).items()})
    return text.format(**names)


def _adventure(voyage: dict, path: dict):
    """The adventure a route leads to (a dict from the theme's ADVENTURES), or None for a trip to a place."""
    adventures = theme_of(voyage).ADVENTURES
    return adventures[path["adventure"]] if path.get("adventure") is not None and path["adventure"] < len(adventures) else None


def _sentence(text: str) -> str:
    return text[0].upper() + text[1:]


def new_voyage(theme_id: str, captain: str, rng=story_random, stops: int = STOPS) -> dict:
    """A fresh voyage, waiting for the first route choice."""
    t = get_theme(theme_id)
    captain = captain if captain in t.CREW else t.DEFAULT_CAPTAIN
    mate, friend = rng.sample([c for c in t.CREW if c != captain], 2)
    places = list(range(len(t.PLACES)))
    rng.shuffle(places)
    boss = rng.randrange(len(t.VILLAINS))
    # A theme with QUEST_PER_BOSS gives each villain their own quest (QUESTS[i] is VILLAINS[i]'s), which may
    # name its own treasure and island.
    quest = boss if getattr(t, "QUEST_PER_BOSS", False) else rng.randrange(len(t.QUESTS))
    port = rng.choice(t.PORTS)
    treasure = t.QUESTS[quest].get("treasure") or rng.choice(t.TREASURES)
    island = t.QUESTS[quest].get("island") or rng.choice(t.ISLANDS)
    voyage = dict(theme=t.ID, captain=captain, mate=mate, friend=friend, boss=boss, quest=quest, port=port,
                  treasure=treasure, island=island, pos=0, stops=stops, length=stops, detours=0, lucky=0, boss_hp=BOSS_HP,
                  misses=0, twisted=False, places=places, paths=None, current=None, phase="choose", won=None, tale="")
    voyage["tale"] = f"{rng.choice(t.WEATHER)} {_sentence(_fill(t.QUESTS[voyage['quest']]['intro'], voyage))}"
    _offer_routes(voyage, rng)
    return voyage


def _offer_routes(voyage: dict, rng):
    """Two routes to pick from, or the boss once the crew arrives. Adds to the tale."""
    t = theme_of(voyage)
    quest = t.QUESTS[voyage["quest"]]
    if voyage["pos"] >= voyage["length"]:
        voyage["phase"], voyage["paths"], voyage["misses"] = "boss", None, 0
        voyage["tale"] += f" {_sentence(_fill(quest['arrive'], voyage))} {voyage['boss_hp']} hits to win!"
        return
    if not voyage["twisted"] and voyage["pos"] >= voyage["length"] / 2:
        voyage["twisted"] = True
        voyage["tale"] += f" {_sentence(_fill(quest['twist'], voyage))}"
    if len(voyage["places"]) < 2:  # two routes need two places; keep the leftover so it isn't offered twice
        fresh = [p for p in rng.sample(range(len(t.PLACES)), len(t.PLACES)) if p not in voyage["places"]]
        voyage["places"] = fresh + voyage["places"]
    adventures = rng.sample(range(len(t.ADVENTURES)), 2)  # two different ones if both routes are adventures
    voyage["paths"] = []
    for d, a in zip(rng.sample(t.DIRECTIONS, 2), adventures):
        path = {"dir": d, "place": voyage["places"].pop(), "lucky": rng.random() < LUCKY}
        if rng.random() < ADVENTURE:
            # Each adventure picks its own cast: which pirate to duel, which ship to battle...
            path["adventure"] = a
            path["cast"] = {key: rng.choice(options) for key, options in t.CAST.items()}
        voyage["paths"].append(path)
    voyage["phase"] = "choose"


def route_label(voyage: dict, path: dict) -> str:
    """The button text, with its emoji: "🧭 Sail north toward the Coral Palace" or "⚔️ Sword fight Cutlass Kate"."""
    t = theme_of(voyage)
    place = t.PLACES[path["place"]][0]
    adventure = _adventure(voyage, path)
    if adventure:
        return f"{adventure['emoji']} {_sentence(_fill(adventure['label'], voyage, place, path.get('cast')))}"
    return f"{t.ROUTE_EMOJI} {t.VERB} {path['dir']} toward {place}"


def choose(voyage: dict, index: int, rng=story_random) -> bool:
    """Take the chosen route. Returns True when a problem comes next (trouble, or the boss)."""
    t = theme_of(voyage)
    path = voyage["paths"][index]
    name, sight, own_trouble = t.PLACES[path["place"]]
    adventure = _adventure(voyage, path)
    voyage["current"] = path  # an adventure's own lines for a miss and a win
    if adventure:
        cast = path.get("cast")
        if path["lucky"]:
            voyage["pos"] += 1
            voyage["lucky"] += 1
            voyage["tale"] = _sentence(_fill(adventure["lucky"], voyage, name, cast))
            voyage["current"] = None
            _offer_routes(voyage, rng)
            return voyage["phase"] != "choose"
        voyage["tale"] = _sentence(_fill(adventure["scene"], voyage, name, cast))
        voyage["phase"], voyage["paths"], voyage["misses"] = "solve", None, 0
        return True
    travel = f"You {t.VERB.lower()} {path['dir']} toward {name}. {sight}"
    if path["lucky"]:
        voyage["pos"] += 1
        voyage["lucky"] += 1
        voyage["tale"] = f"{travel} {_fill(rng.choice(t.LUCKIES), voyage, name)}"
        _offer_routes(voyage, rng)
        return voyage["phase"] != "choose"
    # Half the time it's this place's own trouble; otherwise anything from the big list.
    trouble = own_trouble if rng.random() < 0.5 else rng.choice(t.TROUBLES)
    voyage["tale"] = f"{travel} {_fill(trouble, voyage, name)}"
    voyage["phase"], voyage["paths"], voyage["misses"] = "solve", None, 0
    return True


def solved(voyage: dict, rng=story_random):
    """A whole problem answered right: the crew moves on, or the boss takes a hit."""
    t = theme_of(voyage)
    voyage["misses"] = 0
    if voyage["phase"] == "boss":
        voyage["boss_hp"] -= 1
        if voyage["boss_hp"] <= 0:
            voyage["phase"], voyage["won"] = "done", True
            voyage["tale"] = _sentence(_fill(t.QUESTS[voyage["quest"]]["win"], voyage))
        else:
            left = voyage["boss_hp"]
            voyage["tale"] = f"{_fill(rng.choice(t.BOSS_HITS), voyage)} {left} more hit{'s' if left > 1 else ''}!"
        return
    voyage["pos"] += 1
    path = voyage.get("current")
    adventure = _adventure(voyage, path) if path else None
    voyage["tale"] = (_sentence(_fill(adventure["win"], voyage, t.PLACES[path["place"]][0], path.get("cast"))) if adventure
                      else _fill(rng.choice(t.CHEERS), voyage))
    voyage["current"] = None
    _offer_routes(voyage, rng)


def missed(voyage: dict, rng=story_random):
    """A wrong answer: the same problem stays, the trouble gets worse, and the way gets longer."""
    t = theme_of(voyage)
    path = voyage.get("current")
    adventure = _adventure(voyage, path) if path and voyage["phase"] != "boss" else None
    if adventure and voyage["misses"] == 0:
        # The first miss in an adventure: its own bad moment ("Cutlass Kate knocks your hat off!").
        worse = _sentence(_fill(rng.choice(adventure["worse"]), voyage, t.PLACES[path["place"]][0], path.get("cast")))
    else:
        worse = _fill(rng.choice(t.ESCALATE[min(voyage["misses"], len(t.ESCALATE) - 1)]), voyage)
    voyage["misses"] += 1
    if voyage["phase"] == "boss":
        voyage["boss_hp"] = min(BOSS_MAX_HP, voyage["boss_hp"] + 1)
        voyage["tale"] = f"{boss_name(voyage)} dodges and grows stronger: one more hit needed! {worse}"
    else:
        voyage["length"] += 1
        voyage["detours"] += 1
        voyage["tale"] = f"{worse} {_fill(rng.choice(t.DETOURS), voyage)}"


def boss_name(voyage: dict) -> str:
    return theme_of(voyage).VILLAINS[voyage["boss"]][0]


# ---------- PICTURES ----------
def voyage_svg(voyage: dict) -> str:
    """The way from the start to the boss: a dot per stop (detours in red), the crew, and the boss waiting."""
    t = theme_of(voyage)
    width, left, right = 600, 40, 500
    step = (right - left) / max(voyage["length"], 1)
    stops = voyage.get("stops", STOPS)
    parts = [f'<svg viewBox="0 0 {width} 170" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">',
             f'<title>{voyage["length"] - min(voyage["pos"], voyage["length"])} stops to {voyage["island"]}</title>',
             t.background(width, 170)]
    for i in range(voyage["length"]):
        color = t.STOP_DONE if i < voyage["pos"] else t.STOP_DETOUR if i >= stops else t.STOP_AHEAD
        parts.append(f'<circle cx="{left + i * step:.1f}" cy="124" r="{5 if step >= 12 else 4}" fill="{color}"/>')
    parts.append(t.destination(right + 92, 112))
    if voyage["phase"] != "done" or not voyage["won"]:
        parts.append(f'<g transform="translate({right + 20} 2) scale(.55)">{t.VILLAINS[voyage["boss"]][2]}</g>')
    parts.append(t.vehicle(left + min(voyage["pos"], voyage["length"]) * step, 66, t.crew_art(voyage["captain"])))
    parts.append("</svg>")
    return "".join(parts)


def treasure_route_svg(theme_id: str, wins: int, goal: int, captain: str, caption: str) -> str:
    """Wins toward a treat for the home page: stop to stop, with the theme's prize at the end."""
    t = get_theme(theme_id)
    captain = captain if captain in t.CREW else t.DEFAULT_CAPTAIN
    width, height = 440, 140
    stops = [(34 + i * (360 / goal), 92 - 22 * ((i % 2) * 2 - 1) * (0.6 if i % 3 else 1)) for i in range(goal + 1)]
    parts = [f'<svg viewBox="0 0 {width} {height}" width="100%" xmlns="http://www.w3.org/2000/svg" role="img">',
             f'<title>{caption}</title>', t.background(width, height),
             '<polyline points="' + " ".join(f"{x:.0f},{y:.0f}" for x, y in stops) +
             f'" fill="none" stroke="{t.ROUTE_LINE}" stroke-width="3" stroke-dasharray="2 9" stroke-linecap="round"/>']
    parts += [t.route_stop(x, y, i <= wins) for i, (x, y) in enumerate(stops[:-1])]
    parts.append(t.route_goal(*stops[-1]))
    hx, hy = stops[min(wins, goal)]
    parts += [f'<g transform="translate({hx - 15:.0f} {hy - 38:.0f}) scale(.26)">{t.crew_art(captain)}</g>',
              f'<text x="{width / 2:.0f}" y="{height - 10}" font-size="15" font-weight="bold" text-anchor="middle" '
              f'font-family="sans-serif" fill="#fff">{caption}</text>', "</svg>"]
    return "".join(parts)

"""Story theme: an original pirate crew sails to an island and fights the boss there. (The engine is story.py.)

Every theme module has the same names: the words the app shows, the crew and villains, the story pieces, and the
pictures for the map. Characters are drawn as SVG in a 120 x 160 box, standing at y = 150.
"""
from story_art import SHADOW, angry_eyes, person_art, _tricorn

ID = "pirates"
TITLE = "Pirates"
EMOJI = "🏴‍☠️"
GAME = "voyage"                 # "New voyage", "3 voyages won"
GAME_LONG = "pirate voyage"     # in the email to the parent
START = "⛵ Set sail"
HOME_CTA = "Set sail! ⛵"
VERB = "Sail"                   # "Sail north toward the Coral Palace"
ROUTE_EMOJI = "🧭"
COIN = "💰"                     # wins toward the treat
GOAL = "the treasure"
LOST_EMOJI = "🌊"

# ---------- THE CREW ----------
# id: (full name, short name, job, power, look)
CREW = {
    "kit": ("Captain Kit Ember", "Kit", "Captain", "Foxfire lantern: lights the way through any fog.",
            dict(skin="light", hair="#e8641c", cut="bob", hair_back=True, ears="#e8641c", tail="#e8641c", eyes="#2e8a57",
                 shirt="#fff4e0", vest="#c0392b", pants="#2b3a55", hat="bandana", hat_color="#e23d3d", prop="lantern",
                 grin=True, freckles=True)),
    "marlo": ("Marlo Tidewhistle", "Marlo", "Helmsman", "Blows his conch and dolphins pull the ship.",
              dict(skin="brown", hair="#1f2a44", cut="swoop", eyes="#2bb3c0", shirt="#2bb3c0", pants="#f4d58d",
                   hat="headband", hat_color="#fff", prop="conch")),
    "nell": ("Nell Brassgear", "Nell", "Inventor", "Builds anything from scrap: cannons, gliders, cookie machines.",
             dict(skin="tan", hair="#6b3b1f", cut="bob", hair_back=True, eyes="#7650d0", shirt="#8a6d3b", pants="#3a3a3a",
                  hat="goggles", hat_color="#7fd3ff", prop="wrench", grin=True)),
    "bramble": ("Big Bramble", "Bramble", "Deckhand", "Gentle giant who can lift the anchor with one hand.",
                dict(skin="dark", hair="#2f8a57", cut="buzz", eyes="#6b4a2b", shirt="#2f8a57", vest="#1d5e3a",
                     pants="#6b4a2b", prop="anchor")),
    "pip": ("Pip Stormkite", "Pip", "Lookout", "Spots islands from the crow's nest before anyone else.",
            dict(skin="light", hair="#f6c945", cut="spiky", eyes="#3b82c4", shirt="#3b82c4", pants="#fff", hat="cap",
                 hat_color="#e8761f", prop="spyglass", grin=True, freckles=True)),
    "sable": ("Sable", "Sable", "Ship's cat, navigator", "Always knows which way is north. Never gets lost.",
              dict(skin="#4a4a5a", hair="#4a4a5a", cut="tuft", ears="#4a4a5a", tail="#4a4a5a", eyes="#f6c945",
                   shirt="#7650d0", pants="#4a4a5a", hat="tricorn", hat_color="#1b1b2b", prop="compass")),
}
DEFAULT_CAPTAIN = "kit"


def crew_art(crew_id: str) -> str:
    """The SVG pieces of one crew member, in the 120 x 160 box."""
    return person_art(CREW.get(crew_id, CREW[DEFAULT_CAPTAIN])[4])


# ---------- THE VILLAINS ----------
_TENTACLES = "".join(f'<path d="M{x + 4} 100 Q{x - 6 + i * 3} 128 {x + (10 if i % 2 else -4)} 148" stroke="#7b3fa0" '
                     'stroke-width="10" fill="none" stroke-linecap="round"/>' for i, x in enumerate((24, 40, 56, 72, 88)))

# (name, what they do, art)
VILLAINS = [
    ("Admiral Inkspill", "Sprays ink so you can't see the numbers.", SHADOW + _TENTACLES +
     '<path d="M26 104 Q20 40 60 30 Q100 40 94 104 Z" fill="#9b59b6"/><g fill="#c39bd3"><circle cx="40" cy="92" r="4"/>'
     '<circle cx="80" cy="94" r="5"/><circle cx="62" cy="98" r="3"/></g>' + angry_eyes(70) +
     '<path d="M50 84 Q60 80 70 84" stroke="#3a1450" stroke-width="3" fill="none"/>' + _tricorn("#1b1b2b")),
    ("Baron Rustjaw", "A clockwork pirate. His gears grind when he's wrong.", SHADOW +
     '<rect x="44" y="118" width="12" height="30" fill="#6d7b88"/><rect x="64" y="118" width="12" height="30" fill="#6d7b88"/>'
     '<rect x="32" y="92" width="56" height="32" rx="6" fill="#8a97a6"/><circle cx="60" cy="108" r="9" fill="#c0703a" stroke="#7a4020" stroke-width="3"/>'
     '<rect x="28" y="30" width="64" height="58" rx="10" fill="#9aa7b4" stroke="#5b6874" stroke-width="3"/>'
     '<rect x="34" y="72" width="52" height="14" fill="#b5612a"/>'
     '<path d="M38 72 V86 M46 72 V86 M54 72 V86 M62 72 V86 M70 72 V86 M78 72 V86" stroke="#7a3a18" stroke-width="2"/>'
     '<circle cx="46" cy="52" r="8" fill="#ff3b30"/><circle cx="46" cy="52" r="3" fill="#fff"/>'
     '<rect x="66" y="46" width="16" height="10" rx="2" fill="#1b1b2b"/><path d="M60 30 V18" stroke="#5b6874" stroke-width="3"/>'
     '<circle cx="60" cy="16" r="4" fill="#ff3b30"/>'),
    ("Madame Maelstrom", "Spins whirlpools that pull the ship off course.", SHADOW +
     '<path d="M30 148 Q60 80 90 148 Z" fill="#1e7fa6"/>'
     '<path d="M40 140 Q60 120 78 136 Q64 128 52 140 M48 124 Q60 112 72 122" stroke="#9fe3ff" stroke-width="3" fill="none"/>'
     '<path d="M36 66 Q34 20 60 18 Q86 20 84 66 L92 96 L28 96 Z" fill="#0c3b5c"/><circle cx="60" cy="62" r="24" fill="#bfe6dd"/>'
     + angry_eyes(62, 50, 70, "#7ff0ff") +
     '<path d="M52 74 Q60 70 68 74" stroke="#0c3b5c" stroke-width="2.5" fill="none"/>'
     '<path d="M40 98 Q60 92 80 98 L84 122 L36 122 Z" fill="#7650d0"/>'
     '<path d="M60 18 Q50 6 64 4 Q58 10 66 14" stroke="#7ff0ff" stroke-width="3" fill="none"/>'),
    ("Grimfin", "A shark brute who chomps wrong answers.", SHADOW +
     '<rect x="44" y="120" width="12" height="28" rx="5" fill="#3c4a5a"/><rect x="64" y="120" width="12" height="28" rx="5" fill="#3c4a5a"/>'
     '<path d="M32 96 Q60 86 88 96 L90 126 L30 126 Z" fill="#7b2d2d"/><path d="M60 8 L70 34 L52 34 Z" fill="#5f7d95"/>'
     '<ellipse cx="60" cy="62" rx="36" ry="32" fill="#6f8ea8"/><path d="M30 72 Q60 104 90 72 Q60 84 30 72 Z" fill="#fff"/>'
     '<path d="M34 74 l4 6 l4 -5 l4 6 l4 -6 l4 6 l4 -6 l4 6 l4 -6 l4 6 l4 -5 l4 5" stroke="#6f8ea8" stroke-width="2" fill="none"/>'
     + angry_eyes(54, 44, 76) +
     '<path d="M26 58 Q18 50 22 42 M94 58 Q102 50 98 42" stroke="#5f7d95" stroke-width="3" fill="none"/>'),
    ("Captain Fogbottle", "A ghost who lives in a bottle and hides in the mist.", SHADOW +
     '<rect x="46" y="12" width="28" height="8" rx="3" fill="#a0703e"/>'
     '<path d="M48 20 H72 V34 Q86 40 86 52 V140 Q60 152 34 140 V52 Q34 40 48 34 Z" fill="#cfe9e2" fill-opacity=".55" stroke="#7aa89c" stroke-width="3"/>'
     '<path d="M42 128 Q38 70 60 64 Q82 70 78 128 L72 120 L66 128 L60 120 L54 128 L48 120 Z" fill="#fff"/>'
     + angry_eyes(92, 52, 68, "#5ad1ff") +
     '<ellipse cx="60" cy="106" rx="5" ry="6" fill="#33405a"/><path d="M42 74 Q60 50 78 74 Q60 66 42 74 Z" fill="#1b1b2b"/>'),
    ("The Coral Duchess", "Her coral crown grows spikes when she's angry.", SHADOW +
     '<path d="M34 148 Q38 100 60 96 Q82 100 86 148 Z" fill="#ff6f91"/>'
     '<path d="M40 140 Q60 128 80 140" stroke="#ffd1dc" stroke-width="3" fill="none"/><circle cx="60" cy="70" r="28" fill="#f5c6a5"/>'
     + angry_eyes(70) +
     '<path d="M50 84 Q60 80 70 84" stroke="#a0304e" stroke-width="3" fill="none"/>'
     '<path d="M32 52 L36 24 L42 44 L48 14 L54 40 L60 8 L66 40 L72 14 L78 44 L84 24 L88 52 Q60 40 32 52 Z" fill="#ff4f6d"/>'),
    ("Lord Thunderhull", "A living warship. Every cannon is a times table.", SHADOW +
     '<path d="M18 104 H102 L90 146 H30 Z" fill="#6b4120"/><path d="M18 104 H102 L100 112 H20 Z" fill="#8b5a2b"/>'
     '<g fill="#1b1b2b"><circle cx="38" cy="124" r="6"/><circle cx="60" cy="124" r="6"/><circle cx="82" cy="124" r="6"/></g>'
     '<rect x="56" y="40" width="8" height="64" fill="#4a2c14"/>'
     '<path d="M28 30 Q22 8 44 10 Q52 -2 70 6 Q92 0 96 20 Q108 30 92 40 H32 Q18 40 28 30 Z" fill="#4b5563"/>'
     + angry_eyes(26, 48, 72) +
     '<path d="M58 40 L50 56 L60 56 L52 74" stroke="#ffeb3b" stroke-width="4" fill="none" stroke-linejoin="round"/>'),
    ("Barnacle Bess", "So old and crusty that barnacles grow on her coat.", SHADOW +
     '<rect x="46" y="120" width="11" height="28" rx="5" fill="#2b3a55"/><rect x="63" y="120" width="11" height="28" rx="5" fill="#2b3a55"/>'
     '<path d="M34 96 Q60 84 86 96 L90 130 L30 130 Z" fill="#3d6b5c"/>'
     '<g fill="#d9d2c0" stroke="#8a8270"><circle cx="42" cy="110" r="4"/><circle cx="76" cy="104" r="5"/>'
     '<circle cx="64" cy="120" r="3.5"/><circle cx="50" cy="124" r="3"/></g>'
     '<circle cx="60" cy="64" r="28" fill="#cfa98a"/>'
     '<path d="M32 56 Q36 30 60 30 Q84 30 88 56 Q70 46 60 50 Q50 46 32 56 Z" fill="#cfd6dc"/>' + angry_eyes(66) +
     '<rect x="64" y="60" width="16" height="12" rx="3" fill="#1b1b2b"/>'
     '<path d="M48 80 Q60 76 72 80" stroke="#6b3b20" stroke-width="3" fill="none"/>' + _tricorn("#3d2b1f")),
    ("Captain Hexwhisker", "A rat sorcerer who scrambles digits with a spell.", SHADOW +
     '<path d="M86 132 Q112 126 106 100" stroke="#b0a0a8" stroke-width="5" fill="none" stroke-linecap="round"/>'
     '<path d="M36 148 Q40 98 60 94 Q80 98 84 148 Z" fill="#3a2550"/><circle cx="60" cy="68" r="26" fill="#9c8c94"/>'
     '<circle cx="36" cy="46" r="11" fill="#9c8c94"/><circle cx="84" cy="46" r="11" fill="#9c8c94"/>'
     '<circle cx="36" cy="46" r="6" fill="#ffb3c6"/><circle cx="84" cy="46" r="6" fill="#ffb3c6"/>'
     + angry_eyes(66, 50, 70, "#b6ff5c") +
     '<circle cx="60" cy="80" r="4" fill="#ff6f91"/>'
     '<path d="M56 82 L30 78 M56 84 L30 88 M64 82 L90 78 M64 84 L90 88" stroke="#4a3a44" stroke-width="1.5"/>'
     '<path d="M22 150 L30 96" stroke="#6b4120" stroke-width="4"/><circle cx="31" cy="92" r="7" fill="#b6ff5c"/>'),
    ("The Gulper", "A deep-sea anglerfish. Don't follow its light!", SHADOW +
     '<path d="M60 40 Q88 10 98 30" stroke="#3a4a6a" stroke-width="4" fill="none"/>'
     '<circle cx="98" cy="32" r="8" fill="#fff36b"/><circle cx="98" cy="32" r="15" fill="#fff36b" opacity=".3"/>'
     '<path d="M16 96 Q22 44 62 44 Q102 44 104 96 Q100 140 60 142 Q20 140 16 96 Z" fill="#2c3e66"/>'
     '<path d="M104 96 L118 80 L118 112 Z" fill="#2c3e66"/><path d="M22 100 Q60 140 100 100 Q60 116 22 100 Z" fill="#1b1b2b"/>'
     '<path d="M26 102 l5 9 l5 -7 l5 9 l5 -8 l5 9 l5 -8 l5 9 l5 -8 l5 9 l5 -8 l5 8 l5 -8" stroke="#fff" stroke-width="2.5" fill="none" stroke-linejoin="round"/>'
     + angry_eyes(78, 44, 76, "#fff36b")),
]


# ---------- THE STORY ----------
# {captain}, {mate}, {friend}: crew names; {boss}; {port}: where it starts; {treasure}; {island}: where it ends.
# Each quest is a whole storyline: how it starts, a twist halfway, the arrival, and the happy ending.
QUESTS = [
    dict(intro="{captain}'s crew sets sail from {port}. {mate} unrolls an old map: {boss} has buried {treasure} somewhere on {island}.",
         twist="Halfway there, a message in a bottle bobs alongside. It's a second map! The treasure is under the tallest palm on {island}.",
         arrive="Land ho! {island} rises out of the waves, and {boss} is standing guard over {treasure}.",
         win="{boss} splashes into the sea! The crew digs under the tallest palm and finds {treasure}."),
    dict(intro="Oh no! {boss} has kidnapped {friend} and sailed off toward {island}. {captain}'s crew races out of {port} to the rescue.",
         twist="A seagull drops a note on deck. It's from {friend}: \"I'm locked in a cage on {island}. Hurry!\"",
         arrive="There's {island}! {friend} is waving from a cage, and {boss} is standing right in front of it.",
         win="{boss} drops the key and runs away. {friend} is free, and the whole crew sails home cheering."),
    dict(intro="The Great Sea Race begins at {port}! The first crew to ring the bell on {island} wins {treasure}. {boss} is racing too, and plays dirty.",
         twist="{boss}'s ship pulls up alongside and fires a cannonball of seaweed! It misses, just barely. They're catching up!",
         arrive="The finish bell on {island} is in sight, and {boss} is right beside you. It's a race to the end!",
         win="Ding! {captain} rings the bell first. The crew wins the Great Sea Race and {treasure}!"),
    dict(intro="A curse has turned all the fish in {port} to stone! Only {treasure} from {island} can break it, and {boss} cast the curse.",
         twist="The sea glows purple. {boss}'s curse is spreading! {mate} says the crew must hurry.",
         arrive="{island} is wrapped in purple fog. {boss} holds {treasure} high, laughing.",
         win="{boss} drops {treasure}! It glows gold, the curse breaks, and every fish in {port} swims free again."),
]

# (name, what you see, its own trouble)
PLACES = [
    ("the Coral Palace", "Mermaid guards wave from pink towers.",
     "A mermaid guard blocks the gate with her trident. She opens it for the right answer."),
    ("the Great Statue", "A stone giant holds a lantern over the sea.",
     "The statue's eyes light up and it asks a riddle in a booming voice."),
    ("Lantern Lighthouse", "The lighthouse keeper rings a bell in welcome.",
     "The lighthouse lamp has gone out! Fix the light so ships don't crash."),
    ("the Whisper Caves", "Echoes giggle back at the crew.",
     "The cave splits three ways, and only one number marks the way out."),
    ("the Sunken Library", "Books float in bubbles under the water.",
     "A book bubble pops open to a locked page. Solve it to read the clue."),
    ("Cinnamon Cove", "The whole cove smells like warm cinnamon rolls.",
     "The baker crab will trade a map piece for help with her recipe."),
    ("Thunder Rock", "Lightning dances around a black rock.",
     "A strong gust of wind snaps the sail! Solve this to stitch it back together."),
    ("the Glass Reef", "The water is so clear you can see turtles below.",
     "Crunch! The hull scrapes the glass coral. Patch it fast."),
    ("Moonwell Harbor", "Lanterns float on the water like little moons.",
     "The harbor gate only opens for the right toll number."),
    ("Old Turtle Island", "The island blinks. It's a giant sleepy turtle!",
     "The turtle wakes up grumpy and wants a math puzzle before you can pass."),
    ("the Floating Market", "Boats sell fruit, maps and squeaky toys.",
     "A merchant mixes up your change. Work out what you're owed."),
    ("the Singing Cliffs", "The wind hums tunes through the rocks.",
     "The song is so loud the crew can't hear the captain! Signal the number instead."),
    ("Mango Lagoon", "Mangoes drop into the water with a plop.",
     "Monkeys steal the snacks! Win them back with the right answer."),
    ("the Iron Bridge", "A huge bridge stretches between two islands.",
     "The bridge is down. The bridge keeper raises it for the right number."),
    ("Seaglass Bay", "The beach sparkles green and blue.",
     "Fog rolls in. {mate} needs a number to steer by."),
    ("the Volcano Springs", "Warm bubbles fizz around the ship.",
     "The volcano rumbles! Count out the safe path between the hot rocks."),
]

# Trouble on the way: the problem is how the crew gets past it.
TROUBLES = [
    # weather
    "A strong gust of wind snaps the sail! Solve this to stitch it back together.",
    "Thick fog rolls in and the crew can't see the bow. {mate} needs a number to steer by.",
    "Lightning cracks the mast! Work this out to brace it.",
    "The wind dies completely. Solve this to keep the oars rowing together.",
    "Hail pings off the deck like marbles! Solve this to get the crew under cover.",
    "A waterspout is spinning toward the ship! Work out which way to turn.",
    # sea creatures
    "A sea serpent rises from the water. It lets you pass if you answer its riddle.",
    "A grumpy giant crab clamps onto the anchor chain. Solve this to tickle it loose.",
    "A school of jellyfish glows all around the ship. Count your way through without a sting.",
    "A friendly whale asks for help with her homework before she'll move out of the way.",
    "A pod of noisy seals climbs aboard and won't leave until you solve their puzzle.",
    "A giant octopus juggles the cannonballs! Work this out to get them back.",
    "Pufferfish puff up and block the channel. Solve this before they float away.",
    # ship trouble
    "The hull springs a leak! Work out how many buckets to bail.",
    "The cannon jams. Fix it with this.",
    "The rudder gets stuck in seaweed. Solve this to cut it free.",
    "The anchor chain tangles. Count it out to free it.",
    "Termites are snacking on the deck! Work this out to patch the planks.",
    "The ship's wheel spins loose. Fix it with the right number.",
    # crew trouble
    "{mate} drops the compass overboard! Work out the heading without it.",
    "Everyone is seasick except {captain}. Solve this to keep the ship on course.",
    "Seagulls steal the snacks! Work this out to win them back.",
    "{mate} fell asleep on lookout duty. Solve this to wake everyone up in time.",
    "The cook burned the soup and the crew is grumpy. A good answer cheers them up.",
    "{mate} got tangled in the ropes, upside down. Solve this to get them down.",
    # rivals and enemies
    "{boss}'s scouts send a coded message. Crack it!",
    "A rival pirate ship blocks the way and challenges you to a math duel.",
    "A spy is hiding in a barrel! Work this out to catch them.",
    "Navy patrol boats ask for the secret password. Work it out fast.",
    "{boss}'s parrot is spying from the mast. Solve this to shoo it away.",
    # puzzles, locks and maps
    "Rain smudges the map. {mate} needs this answer to find the right heading.",
    "A barrel of supplies floats by, shut with a number lock.",
    "The map has a riddle written on the back. Solve it to read the next clue.",
    "A floating door with a combination lock bobs past. What's behind it?",
]

# A wrong answer: the trouble gets worse each time (level 1, 2, 3+) and the route gets a detour stop.
ESCALATE = [
    ["Uh oh, that made it worse!", "Not quite, and the trouble is growing!", "Wrong number! Things just got trickier."],
    ["Now it's really bad! The crew is starting to panic.", "{mate} shouts: \"Hurry, Captain! It's getting worse!\"",
     "Oh no, it's twice as bad now!"],
    ["This is the worst trouble the crew has ever seen! Everyone hold on!",
     "The ship is rocking like crazy! Even {boss} can hear the yelling.",
     "{mate} grabs the mast: \"One more try, Captain. We believe in you!\""],
]
DETOURS = [
    "The ship drifts off course: a detour adds one more stop.",
    "A reef blocks the way ahead, so the ship has to go around. One more stop.",
    "A storm pushes the ship backwards. One more stop to the island.",
    "{boss}'s scouts chase the ship off the map. One more stop.",
    "A whirlpool spins the ship the wrong way. One more stop.",
    "A sandbar blocks the channel; the long way around adds one more stop.",
    "Sharks circle the ship, so it takes the long way. One more stop.",
    "A wave washes the map overboard, and the crew gets lost. One more stop.",
    "Barnacles slow the ship to a crawl. One more stop.",
    "The ship sails in a circle. Oops! One more stop.",
    "A sea witch's fog makes the crew forget the way. One more stop.",
    "Rocks ahead! Swerving around them adds one more stop.",
]
# A lucky route: one problem fewer.
LUCKIES = [
    "Smooth sailing! A warm current carries you past {place} and on ahead. You skip a problem!",
    "Dolphins race alongside and pull the ship ahead. You skip a problem!",
    "{mate} spots a secret shortcut near {place}. You arrive early and skip a problem!",
    "The wind turns perfect and the sails fill. You fly past {place} and skip a problem!",
    "A friendly whale gives the ship a ride on her back. You skip a problem!",
    "A message in a bottle has a shortcut drawn on it. You skip a problem!",
    "A rainbow points the way, and it's a shortcut! You skip a problem!",
    "Flying fish lead the ship through a hidden channel. You skip a problem!",
    "The tide rises just right and the ship floats over the sandbars. You skip a problem!",
    "A kind lighthouse keeper flashes a signal: a faster route! You skip a problem!",
    "{boss}'s scouts take a wrong turn and leave a clear path. You skip a problem!",
    "A sea turtle shows {mate} an underwater tunnel. You skip a problem!",
    "Seagulls carry a rope and tow the ship ahead. You skip a problem!",
    "A mermaid trades a magic shell that calls up a fast wind. You skip a problem!",
    "You find a hidden current that sweeps right past {place}. You skip a problem!",
]
CHEERS = ["Nice! The crew cheers and the ship sails on.", "That did it! Onward!",
          "{mate} gives a thumbs up. Full speed ahead!", "Perfect! The way is clear."]
BOSS_HITS = ["Direct hit! {boss} wobbles.", "Bonk! {boss} stumbles backwards.", "Ka-boom! {boss} spins around, dizzy."]
WEATHER = ["The sun is bright and the sea is calm.", "Clouds race across a windy sky.",
           "A pink sunrise lights up the water.", "Stars are still out as the ship leaves."]
PORTS = ["Pebble Port", "Saltbread Harbor", "Kettle Bay", "Driftwood Dock"]
TREASURES = ["the Golden Compass", "the Crown of Tides", "the Star Pearl", "the Sunstone Chest"]
ISLANDS = ["Skull Rock Isle", "Ember Isle", "Starfall Island", "Mistwood Atoll"]
DIRECTIONS = ["north", "south", "east", "west"]



# Adventures: the other kind of route. The problem is how the crew wins it. A label starts lowercase (it's
# capitalized when shown). {place} is the route's place; {foe}, {ship}, {monster} come from CAST.
ADVENTURES = [
    dict(emoji="⚔️", label="sword fight {foe}",
         scene="Clang! {foe} leaps onto the deck swinging a cutlass. Every right answer is a perfect block!",
         worse=["{foe} slices the feather right off {captain}'s hat!", "{foe} chases the crew up the rigging!",
                "Clang! {foe} knocks the sword out of {captain}'s hand!"],
         win="Swish! {captain} flicks the cutlass out of {foe}'s hand. It spins through the air and lands in the sea. Splash!",
         lucky="{foe} trips over a mop bucket and tumbles overboard before the fight even starts. You skip a problem!"),
    dict(emoji="🔫", label="duel {foe} at ten paces on {place}",
         scene="{foe} slaps {captain} with a glove: \"A duel! Ten paces, at sunrise!\" Solve this to aim true.",
         worse=["{foe}'s shot knocks a coconut onto {captain}'s head. Bonk!",
                "Missed! The shot pings off the ship's bell. Ding!", "{foe} hides behind a palm tree and laughs."],
         win="Bang! {captain}'s shot knocks the pistol right out of {foe}'s hand, and {foe} runs off yelling.",
         lucky="{foe}'s gunpowder is soggy, and the pistol just goes fizzle. {foe} gives up! You skip a problem!"),
    dict(emoji="💥", label="battle {ship}",
         scene="{ship} sails out of the mist with every cannon pointed at you! Solve this to aim the cannons.",
         worse=["Boom! A cannonball rips a hole in the sail!", "A cannonball splashes so close that everyone gets soaked!",
                "Crunch! A hit on the deck, and water sloshes in!"],
         win="Boom! A perfect shot snaps the mast of {ship}, and it drifts away in circles.",
         lucky="{ship} runs onto a sandbar and gets stuck. No battle needed! You skip a problem!"),
    dict(emoji="🪝", label="swing aboard {ship} and grab their treasure",
         scene="{captain} grabs a rope and swings across to {ship}! Their crew draws swords. Win this to grab their treasure.",
         worse=["The rope snaps and {captain} lands in a barrel of pickles!", "Their crew pushes everyone back to the rail!"],
         win="The crew of {ship} surrenders and hands over a chest of gold coins and their best snacks!",
         lucky="The crew of {ship} is fast asleep. {captain} tiptoes in and grabs the treasure. You skip a problem!"),
    dict(emoji="🐙", label="wrestle the {monster}",
         scene="The {monster} rises from the deep and wraps a slimy tentacle around the ship!",
         worse=["The {monster} squeezes, and the whole ship creaks!", "The {monster} squirts ink all over the deck!"],
         win="The {monster} lets go, sneezes, and swims away sulking.",
         lucky="The {monster} just wanted a hug. It gives the ship a squeeze and swims away. You skip a problem!"),
    dict(emoji="💀", label="explore the haunted shipwreck near {place}",
         scene="Skeleton pirates rattle out of the old shipwreck, swords raised! Solve this to send them back to sleep.",
         worse=["A skeleton steals {mate}'s hat and puts it on its skull!", "More skeletons climb out of the hold. Rattle rattle!"],
         win="The skeletons fall apart into a pile of bones, and the crew finds a bag of old gold coins!",
         lucky="The skeletons are taking a nap. The crew sneaks past and finds a shortcut map. You skip a problem!"),
    dict(emoji="⛏️", label="dig for buried treasure on {place}",
         scene="X marks the spot on {place}! The crew digs and digs, and hits a chest with a number lock.",
         worse=["The hole fills up with seawater!", "A grumpy crab pinches {mate}'s toe!"],
         win="Click! The chest pops open, and it's full of gold coins and jewels!",
         lucky="A helpful crab has already dug up the chest and is guarding it for you. You skip a problem!"),
    dict(emoji="🏃", label="outrun the Royal Navy",
         scene="Navy warships spot the pirate flag and give chase! Solve this to catch the wind and escape.",
         worse=["The navy is getting closer!", "A navy cannonball splashes right behind the ship!"],
         win="The ship zooms into a hidden cove, and the navy sails right past. Escaped!",
         lucky="The navy captain is looking the wrong way through his spyglass. You slip away and skip a problem!"),
    dict(emoji="🎲", label="play {foe} at dice for a treasure map",
         scene="{foe} bets a treasure map on a game of dice. Win this round to take the map!",
         worse=["{foe} is winning and laughing like a seagull!", "{foe} rolls a double six!"],
         win="{captain} wins! {foe} grumbles and hands over the treasure map.",
         lucky="{foe} rolls the dice right off the table and into the sea, then gives up. You skip a problem!"),
    dict(emoji="🦜", label="rescue a parrot from {foe}",
         scene="{foe} has locked a talking parrot in a cage. It squawks: \"Help! Help! Solve the puzzle!\"",
         worse=["The parrot squawks: \"Wrong! Wrong!\"", "{foe} grabs the cage and runs!"],
         win="The cage pops open, and the parrot joins your crew. It squawks: \"Clever captain! Clever captain!\"",
         lucky="The parrot picks the lock with its beak and flies to your ship. You skip a problem!"),
    dict(emoji="⛵", label="race {ship} around {place}",
         scene="{ship} wants a race around {place} and back. Solve this to fill the sails!",
         worse=["{ship} pulls ahead!", "Your sails flap loose in the wind!"],
         win="Your ship wins the race by a nose! The crew of {ship} throws their hats in the water.",
         lucky="{ship} gets tangled in seaweed at the start. You win easily! You skip a problem!"),
]
# The cast an adventure draws from. Lines may name the boss.
CAST = {
    "foe": ["Cutlass Kate", "Peg-Leg Percy", "One-Boot Barnaby", "Scurvy Sam", "Captain Greybeard",
            "{boss}'s first mate", "a skeleton swordsman"],
    "ship": ["the Black Barnacle", "the Rusty Kraken", "the Salty Shark", "the Grumpy Gull", "{boss}'s warship"],
    "monster": ["giant squid", "sea serpent", "kraken", "giant lobster"],
}


# ---------- PICTURES ----------
def background(width, height):
    """The sea under the voyage map."""
    return (f'<rect width="{width}" height="{height}" rx="16" fill="#0f6fa8"/>'
            '<g stroke="#ffffff30" stroke-width="2" fill="none">'
            + "".join(f'<path d="M{(i * 97) % 540} {20 + i * 26} q15 -8 30 0 t30 0"/>' for i in range(6)) + '</g>')


def destination(x, y):
    """The island at the end of the voyage, centered on x, its beach at about y."""
    x -= 46
    return (f'<ellipse cx="{x}" cy="{y + 14}" rx="46" ry="14" fill="#2b8fbf" opacity=".6"/>'
            f'<ellipse cx="{x}" cy="{y + 6}" rx="38" ry="14" fill="#f4d58d"/>'
            f'<path d="M{x - 4} {y + 4} Q{x - 2} {y - 22} {x + 6} {y - 34}" stroke="#7a4b24" stroke-width="4" fill="none"/>'
            f'<path d="M{x + 6} {y - 34} q-22 -2 -26 10 q14 -12 26 -10 q-6 -20 -24 -18 q18 2 24 18 q10 -20 26 -14 '
            f'q-18 0 -26 14 q20 -4 26 10 q-12 -10 -26 -10 Z" fill="#2f8a57"/>')


def vehicle(x, y, captain_art, scale=1.0):
    """The ship with the captain on deck; x is its middle, y its top."""
    return (f'<g transform="translate({x - 34 * scale:.1f} {y:.1f}) scale({scale})">'
            '<path d="M0 46 H68 L58 66 H10 Z" fill="#7a4b24"/><rect x="32" y="4" width="4" height="44" fill="#5a3518"/>'
            '<path d="M36 8 Q58 22 36 40 Z" fill="#fff8ec"/><circle cx="44" cy="24" r="5" fill="#e8641c"/></g>'
            f'<g transform="translate({x - 30 * scale:.1f} {y - 10 * scale:.1f}) scale({0.3 * scale})">{captain_art}</g>')


STOP_DONE, STOP_AHEAD, STOP_DETOUR = "#f4d58d", "#ffffff66", "#ff6b6b"
ROUTE_LINE = "#fff"


def route_stop(x, y, reached):
    """A won voyage on the home page's road to the treat: a little island."""
    return f'<ellipse cx="{x:.0f}" cy="{y + 4:.0f}" rx="16" ry="6" fill="{"#f4d58d" if reached else "#cde7f5"}"/>'


def route_goal(x, y):
    """The treasure chest at the end of the road."""
    return (f'<ellipse cx="{x:.0f}" cy="{y + 6:.0f}" rx="24" ry="8" fill="#f4d58d"/>'
            f'<g transform="translate({x - 14:.0f} {y - 18:.0f}) scale(.65)"><rect x="0" y="14" width="44" height="26" rx="4" '
            'fill="#8b5a2b" stroke="#5a3518" stroke-width="3"/><path d="M0 18 Q22 -6 44 18 Z" fill="#a0703e" '
            'stroke="#5a3518" stroke-width="3"/><rect x="18" y="18" width="8" height="10" fill="#f6c945"/></g>')

"""Story theme: anime superheroes (Autumn and Molly, with their sidekicks) dash across a winter city to the villain's lair.

Same names as pirates.py and space.py (see story.py for the engine). Characters are drawn as SVG in a
120 x 160 box, standing at y = 150. Autumn and Molly are cut out of the family's anime picture (art/autumn.webp
and art/molly.webp): Autumn in a pink lotus áo dài, Molly in a teal cherry-blossom áo dài. Any other hero or
villain with a picture in art/ (art_id of their name, e.g. art/cocoa.webp, art/baron-blackout.webp) uses it
in place of the drawing.
"""
from pathlib import Path

from story_art import SHADOW, person_art

ART_DIR = Path(__file__).resolve().parent / "art"

ID = "heroes"
TITLE = "Heroes"
EMOJI = "⚡"
GAME = "quest"                  # "New quest", "3 quests won"
GAME_LONG = "superhero quest"   # in the email to the parent
START = "⚡ Power up"
HOME_CTA = "Power up! ⚡"
VERB = "Dash"                   # "Dash left toward the Lantern Bridge"
ROUTE_EMOJI = "⚡"
COIN = "💎"                     # wins toward the treat
GOAL = "the Hero Crystal"


def _sparkle(x, y, r, fill):
    """A four-pointed twinkle."""
    return (f'<path d="M{x} {y - r} Q{x + r * .2} {y - r * .2} {x + r} {y} Q{x + r * .2} {y + r * .2} {x} {y + r} '
            f'Q{x - r * .2} {y + r * .2} {x - r} {y} Q{x - r * .2} {y - r * .2} {x} {y - r} Z" fill="{fill}"/>')


# ---------- THE HEROES ----------
_HAIR = "#1f1418"

_COCOA = (SHADOW +
          # a hot cocoa cup like the ones in the photo, with a little red cape
          '<path d="M38 96 Q22 126 26 148 L94 148 Q98 126 82 96 Z" fill="#ef4444"/>'
          '<path d="M46 140 L50 150 M74 140 L70 150" stroke="#7c2d12" stroke-width="6" stroke-linecap="round"/>'
          '<path d="M36 62 L84 62 L78 142 Q60 148 42 142 Z" fill="#fafafa" stroke="#d6d3d1" stroke-width="2"/>'
          '<path d="M39 92 L81 92 L79 116 L41 116 Z" fill="#a16207"/>'
          '<path d="M52 100 q4 -4 8 0 q4 4 8 0" stroke="#fde68a" stroke-width="2" fill="none"/>'
          '<rect x="32" y="52" width="56" height="12" rx="4" fill="#fff" stroke="#d6d3d1" stroke-width="2"/>'
          '<rect x="42" y="46" width="36" height="8" rx="3" fill="#fff" stroke="#d6d3d1" stroke-width="2"/>'
          '<path d="M50 40 q-4 -8 2 -14 M60 38 q-4 -8 2 -16 M70 40 q-4 -8 2 -14" stroke="#e7e5e4" stroke-width="3" '
          'fill="none" stroke-linecap="round"/>'
          '<path d="M38 104 Q24 110 26 124" stroke="#fafafa" stroke-width="6" stroke-linecap="round" fill="none"/>'
          '<path d="M82 104 Q96 98 98 86" stroke="#fafafa" stroke-width="6" stroke-linecap="round" fill="none"/>'
          '<ellipse cx="50" cy="78" rx="4.5" ry="6" fill="#1b1b2b"/><ellipse cx="70" cy="78" rx="4.5" ry="6" fill="#1b1b2b"/>'
          '<circle cx="51.5" cy="75.5" r="1.8" fill="#fff"/><circle cx="71.5" cy="75.5" r="1.8" fill="#fff"/>'
          '<ellipse cx="44" cy="86" rx="4" ry="2.4" fill="#fda4af"/><ellipse cx="76" cy="86" rx="4" ry="2.4" fill="#fda4af"/>'
          '<path d="M55 85 Q60 90 65 85" stroke="#7c2d12" stroke-width="2.2" fill="none" stroke-linecap="round"/>'
          + _sparkle(100, 80, 6, "#fde68a"))

_KUMO = (SHADOW +
         # a fluffy cloud kitten the heroes ride on
         '<g fill="#f8fafc"><circle cx="34" cy="112" r="20"/><circle cx="58" cy="100" r="28"/><circle cx="86" cy="110" r="22"/>'
         '<ellipse cx="60" cy="128" rx="44" ry="16"/></g>'
         '<g fill="#e2e8f0"><ellipse cx="60" cy="138" rx="36" ry="8"/></g>'
         '<path d="M40 82 L44 58 L58 74 Z M76 82 L74 58 L62 74 Z" fill="#f8fafc"/>'
         '<path d="M44 76 L46 64 L53 73 Z M72 76 L71 64 L65 73 Z" fill="#fbcfe8"/>'
         '<ellipse cx="50" cy="100" rx="5" ry="6.5" fill="#1e293b"/><ellipse cx="70" cy="100" rx="5" ry="6.5" fill="#1e293b"/>'
         '<circle cx="51.5" cy="97.5" r="2" fill="#fff"/><circle cx="71.5" cy="97.5" r="2" fill="#fff"/>'
         '<path d="M56 108 Q60 111 64 108" stroke="#475569" stroke-width="2" fill="none" stroke-linecap="round"/>'
         '<path d="M60 106 l-2 -2 h4 Z" fill="#f472b6"/>'
         '<ellipse cx="42" cy="108" rx="4" ry="2.4" fill="#fbcfe8"/><ellipse cx="78" cy="108" rx="4" ry="2.4" fill="#fbcfe8"/>'
         '<path d="M30 106 h-10 M30 110 l-9 3 M90 106 h10 M90 110 l9 3" stroke="#94a3b8" stroke-width="1.5"/>'
         '<path d="M102 118 Q116 110 110 96 Q106 104 98 106" fill="#f8fafc" stroke="#e2e8f0" stroke-width="2"/>'
         + _sparkle(24, 84, 5, "#bae6fd") + _sparkle(98, 80, 4, "#fde68a"))

_HOOT = (SHADOW +
         # a wise old owl in a hero headband
         '<path d="M50 142 l-4 8 M50 142 l0 8 M50 142 l4 8 M70 142 l-4 8 M70 142 l0 8 M70 142 l4 8" stroke="#f59e0b" '
         'stroke-width="3" stroke-linecap="round"/>'
         '<ellipse cx="60" cy="102" rx="38" ry="44" fill="#8b5e3c"/>'
         '<ellipse cx="60" cy="116" rx="24" ry="28" fill="#e7cfa9"/>'
         '<g stroke="#b08a5f" stroke-width="2" fill="none"><path d="M48 108 q4 4 8 0 q4 4 8 0 q4 4 8 0"/>'
         '<path d="M48 120 q4 4 8 0 q4 4 8 0 q4 4 8 0"/><path d="M50 132 q4 4 8 0 q4 4 8 0 q2 2 4 0"/></g>'
         '<path d="M24 92 Q14 118 30 138 Q34 116 34 96 Z M96 92 Q106 118 90 138 Q86 116 86 96 Z" fill="#6b4226"/>'
         '<path d="M30 64 L26 44 L44 58 Z M90 64 L94 44 L76 58 Z" fill="#6b4226"/>'
         '<circle cx="46" cy="76" r="14" fill="#fff7ed"/><circle cx="74" cy="76" r="14" fill="#fff7ed"/>'
         '<circle cx="46" cy="76" r="7" fill="#1b1b2b"/><circle cx="74" cy="76" r="7" fill="#1b1b2b"/>'
         '<circle cx="48" cy="73" r="2.4" fill="#fff"/><circle cx="76" cy="73" r="2.4" fill="#fff"/>'
         '<circle cx="46" cy="76" r="15" fill="none" stroke="#334155" stroke-width="2.5"/>'
         '<circle cx="74" cy="76" r="15" fill="none" stroke="#334155" stroke-width="2.5"/>'
         '<path d="M61 76 h-2" stroke="#334155" stroke-width="2.5"/>'
         '<path d="M56 86 L64 86 L60 96 Z" fill="#f59e0b"/>'
         '<path d="M26 58 Q60 46 94 58 L94 64 Q60 52 26 64 Z" fill="#dc2626"/>'
         '<path d="M94 60 L108 54 L104 66 Z" fill="#dc2626"/>'
         '<circle cx="60" cy="55" r="4" fill="#fde047"/>')

def portrait(name):
    """A hero drawn from the family's anime picture: her cut-out image (served from /art) in the 120 x 160 box."""
    return ('<ellipse cx="60" cy="151" rx="26" ry="4" fill="rgba(0,0,0,.2)"/>'
            f'<image href="/art/{name}.webp" x="0" y="0" width="120" height="152" preserveAspectRatio="xMidYMax meet"/>')


def art_id(name):
    """The file name a character's picture goes under in art/: "the Number Queen" -> "number-queen"."""
    return "-".join(name.lower().replace("the ", "").split())


def picture_or(name, drawn):
    """The character's anime picture if art/<name>.webp exists, otherwise the drawn SVG."""
    return portrait(name) if (ART_DIR / f"{name}.webp").exists() else drawn

# id: (full name, short name, job, power, look)
CREW = {
    "autumn": ("Autumn, the Leaf Storm", "Autumn", "Wind hero",
               "Whips up a whirlwind of golden autumn leaves that lifts the whole team into the sky.",
               portrait("autumn")),
    "molly": ("Molly, the Twinkle Frost", "Molly", "Frost hero",
              "Throws sparkly snowflake stars that freeze any trouble right where it is.",
              portrait("molly")),
    "cocoa": ("Cocoa", "Cocoa", "Sidekick, a hot cocoa cup", "One warm sip and no hero ever gives up.", picture_or("cocoa", _COCOA)),
    "kumo": ("Kumo", "Kumo", "Cloud kitten", "Puffs up into a fluffy cloud the heroes can fly on.", picture_or("kumo", _KUMO)),
    "hoot": ("Sensei Hoot", "Hoot", "Hero teacher, wise owl", "Knows every secret shortcut in the city.", picture_or("hoot", _HOOT)),
}
DEFAULT_CAPTAIN = "autumn"


def crew_art(crew_id: str) -> str:
    """The SVG pieces of one hero, in the 120 x 160 box."""
    return person_art(CREW.get(crew_id, CREW[DEFAULT_CAPTAIN])[4])


# ---------- THE VILLAINS ----------
# (name, what they do, art)
VILLAINS = [(name, what, portrait(art_id(name))) for name, what in (
    ("Baron Blackout", "Sneaks through the city at night and steals all the lights."),
    ("Queen Thornia", "Grows tangly thorn vines and purple roses over every road in the city."),
    ("Prince Icicle", "Freezes every street in the city into one big slippery ice rink."),
    ("Witch Gloom", "Her crystal ball brews rain clouds over every party in town."),
    ("Lord Chainlock", "Locks every door in the city with glowing green chains."),
    ("the Number Queen", "Scrambles every number in the city so nothing adds up."),
)]


# ---------- THE STORY ----------
# {captain}, {mate}, {friend}: hero names; {boss}; {port}: the hero's home town; {treasure}; {island}: the villain's lair.
# Each villain brings their own quest: QUESTS[i] belongs to VILLAINS[i], with its own treasure and lair.
QUEST_PER_BOSS = True
QUESTS = [
    dict(island="Blackout Castle", treasure="the Sun Pearl",  # Baron Blackout
         intro="{boss} has stolen every light in {port}: the streetlights, the lanterns, even the stars! He hid them all "
               "inside {treasure} at {island}. {captain} and {mate} power up and follow the last flicker of light.",
         twist="One by one, the streetlights behind the heroes blink out. {mate} switches on a hero watch flashlight. Keep going!",
         arrive="{island} is pitch black, except for {treasure} glowing in {boss}'s hand. He smirks from his red throne.",
         win="{boss} lets go of {treasure}, and light bursts across {port}. Every lantern glows, and the stars come back out!"),
    dict(island="the Thorn Palace", treasure="the Spring Seed",  # Queen Thornia
         intro="{boss} has covered every road in {port} with thorny vines and purple roses! Nobody can get to school or the "
               "bakery. Only {treasure} from {island} can make the vines shrink away. {captain} and {mate} power up!",
         twist="The vines are growing faster now, curling up the sides of buildings. {mate} blasts a path through. Hurry!",
         arrive="Purple roses bloom all over {island}. {boss} waits in her rose garden, holding {treasure} in a thorny vase.",
         win="{treasure} sprouts in {captain}'s hands, and every thorn turns into soft green leaves. {port} is full of flowers!"),
    dict(island="the Icicle Palace", treasure="the Warm Heart Crystal",  # Prince Icicle
         intro="{boss} has frozen every street in {port} into one giant ice rink! Buses slide, cars spin, and nobody can "
               "walk to school. {captain} and {mate} power up and head for {island} to find {treasure}.",
         twist="Snowflakes start chasing the heroes, and the hot cocoa is freezing in its cups! {mate} says to hurry.",
         arrive="{island} sparkles like glass. {boss} stands on a balcony of icicles, with {treasure} frozen in a block of ice.",
         win="{treasure} glows warm and golden. The ice melts, the cocoa steams again, and {boss} slips on his own icicle "
             "and slides away!"),
    dict(island="Gloom Tower", treasure="the Rainbow Gem",  # Witch Gloom
         intro="{boss}'s crystal ball is brewing rain clouds over every party in {port}! Birthday cakes are soggy and the "
               "festival is flooded. She stole {treasure}, the only thing that makes the sun shine. {captain} and {mate} power up!",
         twist="Thunder rumbles, and a little gray cloud follows {mate}, raining on nobody else. Keep going!",
         arrive="Rain pours over {island}. {boss} cackles on the top step, with {treasure} sparkling on her big hat.",
         win="{captain} grabs {treasure}, and a huge rainbow stretches over {port}. The sun comes out, and the parties start again!"),
    dict(island="the Chain Fortress", treasure="the Golden Key",  # Lord Chainlock
         intro="{boss} has locked every door in {port} with glowing green chains! The school, the library and the toy store "
               "are all shut. Only {treasure} at {island} can open them again. {captain} and {mate} power up!",
         twist="Green chains are wrapping around the bridges now, too! {mate} spots {treasure} glinting in the tallest tower.",
         arrive="Green chains rattle all over {island}. {boss} grins and twirls {treasure} on his finger.",
         win="Click! {captain} turns {treasure}, and every chain in {port} falls away. The doors swing open, and everyone cheers!"),
    dict(island="the Number Castle", treasure="the Golden Abacus",  # the Number Queen
         intro="{boss} has scrambled every number in {port}! Clocks run backwards, price tags say \"banana\", and nobody knows "
               "when lunch is. {captain} and {mate} power up and race to {island} to win back {treasure}.",
         twist="The numbers on {mate}'s hero watch start jumbling up! Only right answers keep them in order. Hurry!",
         arrive="Glowing purple numbers float all over {island}. {boss} holds {treasure} up high: \"Solve my puzzles, if you can!\"",
         win="{boss} can't believe it: every answer was right! She drops {treasure}, and every number in {port} snaps back "
             "into place."),
]

# (name, what you see, its own trouble)
PLACES = [
    ("the Cherry Blossom Park", "Pink petals swirl in the air like snow.",
     "The petals swirl into a giant tornado! Solve this to calm the wind."),
    ("Ramen Street", "Steamy noodle shops smell delicious.",
     "A noodle cart rolls away down the hill! Work out how to stop it."),
    ("the Neon Arcade", "Game machines beep and flash every color.",
     "A claw machine grabs {mate}'s cape! Solve this to win it back."),
    ("the Lantern Bridge", "Hundreds of paper lanterns glow over the river.",
     "The lanterns go dark, one by one. Light them up with the right number."),
    ("the Rooftop Gardens", "Flowers grow on top of every tall building.",
     "A giant sunflower won't let you pass until you answer its riddle."),
    ("the Crystal Lake", "The water is so clear you can see glowing fish.",
     "The stepping stones only rise up for the right number."),
    ("the Toy Factory", "Friendly robots build toys on long moving belts.",
     "A wind-up robot goes haywire! Enter the code to switch it off."),
    ("the Moon Shrine", "A quiet shrine sits under a giant round moon.",
     "The shrine gate is locked with a number puzzle."),
    ("the Christmas Tree Farm", "Rows of tall pine trees sparkle with fresh snow.",
     "A snowball avalanche rolls down the hill! Work out a safe path."),
    ("the Cocoa Cafe", "Warm cups of cocoa steam on every table.",
     "The cocoa machine overflows! Solve this to turn it off before the cafe floods."),
    ("the Bullet Train Station", "Super-fast trains zoom past with a whoosh.",
     "The ticket machine wants the right fare."),
    ("the Fireworks Festival", "Fireworks pop in red, gold and green.",
     "A firework zooms the wrong way! Solve this to steer it up into the sky."),
    ("the Library Tower", "Books flap their pages like birds.",
     "A book of hero secrets flies away! Catch it with the right answer."),
    ("the Bubble Fountain", "Giant soap bubbles float up from the fountain.",
     "{captain} gets stuck inside a bubble! Solve this to pop it."),
    ("Kite Hill", "Dragon kites dance in the wind.",
     "A dragon kite's string tangles around everyone. Work this out to untangle it."),
    ("the Night Market", "Stalls sell glowing toys and sweet buns.",
     "A shopkeeper mixes up your coins. Work out what you're owed."),
    ("the Ice Rink", "Skaters twirl under twinkling lights.",
     "The ice starts to crack! Solve this to freeze it solid again."),
]

# Trouble on the way: the problem is how the heroes get past it.
TROUBLES = [
    # weather
    "A thunderstorm rumbles overhead! Solve this to make a shield of light.",
    "A gust of wind blows everyone's capes over their faces! Work this out to see again.",
    "Fog rolls in so thick nobody can see. {mate} needs a number to follow.",
    "Hailstones bounce off the sidewalk like popcorn. Work this out to dodge them.",
    "A rainbow appears, but it's upside down! Solve this to flip it.",
    # creatures
    "A giant sleepy panda is napping across the road. It moves for the right number.",
    "A flock of paper cranes swirls around the heroes. Count your way through.",
    "A cheeky crow steals {captain}'s hero badge! Work this out to get it back.",
    "Tiny fox spirits swap all the street signs. Solve this to put them back.",
    "A baby dragon follows the team, sneezing sparks. Work this out to calm it down.",
    "A fluffy cat jumps onto {mate}'s head and won't get off! Solve this to coax it down.",
    # hero trouble
    "{captain}'s power fizzles and only makes bubbles! Solve this to recharge.",
    "{mate} sneezes and freezes their own shoes to the ground. Work this out to melt them free.",
    "Every hero watch starts beeping at once. Solve this to stop the alarm.",
    "The team flies too high and gets stuck in a cloud. Work this out to float back down.",
    "{mate}'s cape gets tangled in a tree. Solve this to free it.",
    "{captain} gets the hero hiccups, and every hiccup is a tiny fireworks pop! Solve this to stop them.",
    # villains
    "{boss}'s minions block the street with a giant wall of jelly. Solve this to bounce over it.",
    "A robot minion beeps a coded message. Crack it!",
    "{boss} sends a storm of sticky goo balloons. Work this out to pop them all.",
    "A rival hero team challenges you to a math race.",
    "{boss}'s spy drone is following the team. Solve this to shoo it away.",
    "{boss} painted fake arrows all over the road. Work out which way is right.",
    # puzzles and locks
    "A treasure box blocks the alley, locked with a number code.",
    "A wise old turtle asks a riddle before you can cross the bridge.",
    "Sensei Hoot sends a puzzle on the hero watch. Solve it to get the next clue.",
    "A secret door behind the bakery has a number lock.",
]

# A wrong answer: the trouble gets worse each time (level 1, 2, 3+) and the way gets a detour stop.
ESCALATE = [
    ["Uh oh, that made it worse!", "Not quite, and the trouble is growing!",
     "Whoops, wrong move! Things just got trickier."],
    ["Now it's really bad! Alarms are ringing all over town.", "{mate} shouts: \"Hurry! It's getting worse!\"",
     "Oh no, it's twice as bad now!"],
    ["This is the biggest trouble the heroes have ever seen! Everyone hold on!",
     "The whole street is shaking! Even {boss} can hear the alarms.",
     "{mate} grabs {captain}'s hand: \"One more try. We believe in you!\""],
]
DETOURS = [
    "The heroes take a wrong turn: a detour adds one more stop.",
    "A traffic jam of flying scooters blocks the way. One more stop.",
    "A strong wind blows the team backwards. One more stop.",
    "{boss}'s minions chase the heroes off the map. One more stop.",
    "The team jumps onto the wrong train. Oops! One more stop.",
    "A giant puddle means going the long way around. One more stop.",
    "Kumo takes a little cloud nap halfway there. One more stop.",
    "The map blows away, and the heroes get lost. One more stop.",
    "Sticky jelly slows everyone down. One more stop.",
    "The bridge is closed for repairs! Going around adds one more stop.",
    "Everyone stops for a cup of cocoa to warm up. One more stop.",
]
# A lucky route: one problem fewer.
LUCKIES = [
    "Whoosh! A gust of wind carries the heroes right past {place}. You skip a problem!",
    "A secret tunnel opens near {place}. You pop out ahead and skip a problem!",
    "Kumo puffs up big and flies everyone over the rooftops. You skip a problem!",
    "A friendly dragon gives the team a ride on her back. You skip a problem!",
    "The bullet train stops right in front of you. Zoom! You skip a problem!",
    "Sensei Hoot shows a faster way past {place}. You skip a problem!",
    "{mate} spots a shortcut through {place}. You skip a problem!",
    "A shooting star zips by, and the heroes ride its sparkly trail. You skip a problem!",
    "A cup of Cocoa's magic cocoa gives everyone super speed. You skip a problem!",
    "A rainbow bridge stretches out from {place}. It's a shortcut! You skip a problem!",
    "{boss}'s minions get lost and leave the road clear. You skip a problem!",
    "A flock of paper cranes lifts the heroes over a wall. You skip a problem!",
]
CHEERS = ["Nice! The heroes cheer and dash on.", "That did it! Onward!",
          "{mate} gives a thumbs up. Hero power!", "Perfect! The way is clear."]
BOSS_HITS = ["Kapow! {boss} wobbles.", "Bam! {boss} tumbles backwards.", "Zing! {boss} spins around, dizzy."]
WEATHER = ["The hero watches glow: time to power up!", "Capes flap in the wind as the team takes off.",
           "The town bells ring: heroes needed!", "Hands in the middle... Team, go!"]  # how each quest opens
PORTS = ["Blossom City", "Lantern Town", "Maple Harbor", "Snowcap Village"]
TREASURES = [quest["treasure"] for quest in QUESTS]  # each villain's quest names its own treasure and lair
ISLANDS = [quest["island"] for quest in QUESTS]
DIRECTIONS = ["up", "down", "left", "right"]


# Adventures: the other kind of route. The problem is how the heroes win it. A label starts lowercase (it's
# capitalized when shown). {place} is the route's place; {foe}, {minions}, {monster}, {rival} come from CAST.
ADVENTURES = [
    dict(emoji="🥋", label="battle {foe} on the rooftops",
         scene="{foe} jumps out on the rooftops and challenges {captain} to a hero battle! Solve this to power up a special move.",
         worse=["{foe} dodges and sticks out their tongue!", "A blast from {foe} knocks {captain}'s hair ribbon sideways!"],
         win="Kapow! {captain}'s special move sends {foe} flying into a pile of soft laundry.",
         lucky="{foe} trips over their own cape and gives up! You skip a problem!"),
    dict(emoji="💨", label="surf the wind over {place}",
         scene="A huge gust lifts the heroes high above {place}. Solve this to steer the wind.",
         worse=["The wind spins everyone like a top!", "A pigeon lands on {mate}'s head!"],
         win="Whoosh! The heroes glide down for a perfect landing.",
         lucky="The wind blows you straight past {place}. You skip a problem!"),
    dict(emoji="👾", label="stop the {minions}",
         scene="A crowd of {minions} marches down the street, making a mess! Solve this to power up a team attack.",
         worse=["The {minions} build a tower and throw jelly!", "More {minions} pop out of the drains!"],
         win="Team attack! The {minions} tumble away like bowling pins.",
         lucky="The {minions} see the heroes coming and run away. You skip a problem!"),
    dict(emoji="🐲", label="tame the {monster}",
         scene="A giant {monster} is stomping through town! Solve this to calm it down.",
         worse=["The {monster} roars so loud the windows rattle!", "The {monster} sits on a bus. Oops!"],
         win="The {monster} purrs, curls up and falls asleep. Shhh.",
         lucky="The {monster} just wanted a snack! You give it a sweet bun, and it waddles away. You skip a problem!"),
    dict(emoji="🎡", label="rescue the kids stuck on the Ferris wheel",
         scene="The Ferris wheel is stuck, and kids are waving from the top! Solve this to get it moving.",
         worse=["The Ferris wheel creaks and wobbles!", "A cart starts swinging back and forth!"],
         win="The wheel turns again, and the kids cheer: \"Thank you, heroes!\"",
         lucky="A friendly giant robot lifts the kids down. You skip a problem!"),
    dict(emoji="🏁", label="race {rival} across town",
         scene="{rival} challenges the team to a race across town! Solve this for a speed boost.",
         worse=["{rival} zooms ahead!", "{captain}'s shoelace comes untied. Oops!"],
         win="{captain} crosses the finish line first! {rival} gives everyone a high five.",
         lucky="{rival} stops to buy ice cream. You win and skip a problem!"),
    dict(emoji="🏯", label="explore the secret dojo at {place}",
         scene="A hidden dojo appears at {place}. The old training robot at the door asks a riddle.",
         worse=["The training robot shoots foam balls! Bonk!", "The floor starts spinning in circles!"],
         win="The training robot bows: \"You may pass.\" Inside is a brand-new power scroll!",
         lucky="The dojo master recognizes {captain} and opens the door. You skip a problem!"),
    dict(emoji="🧊", label="unfreeze the wishing fountain",
         scene="{boss} froze the wishing fountain, and everyone's wishes are stuck inside! Solve this to melt it.",
         worse=["The ice spreads across the sidewalk. Slippery!", "{mate} slides into a snowbank. Poof!"],
         win="The fountain splashes again, and the wishes float up like sparkles.",
         lucky="The sun comes out and melts it all by itself. You skip a problem!"),
    dict(emoji="🛸", label="chase {boss}'s robot drones",
         scene="{boss}'s robot drones zoom over the rooftops! Solve this to catch them.",
         worse=["A drone zaps {captain}'s cape!", "The drones split up and fly in two directions!"],
         win="Zap! The drones fizzle and float gently down.",
         lucky="The drones crash into a billboard. You skip a problem!"),
    dict(emoji="🐱", label="help a lost kitten near {place}",
         scene="A tiny lost kitten is crying near {place}. Solve this to find its way home.",
         worse=["The kitten climbs higher up a tree!", "The kitten sneezes and runs the other way!"],
         win="The kitten is home! Its family gives the heroes warm cookies.",
         lucky="The kitten's mom finds it first and purrs a thank you. You skip a problem!"),
]
# The cast an adventure draws from. Lines may name the boss.
CAST = {
    "foe": ["Thunder Kid", "a sneaky ninja", "{boss}'s bodyguard", "Masked Mimi", "Doctor Bubblegum"],
    "minions": ["jelly goblins", "wind-up robot minions", "shadow bunnies", "goo blobs"],
    "monster": ["lava lizard", "snow yeti", "sea serpent", "noodle monster"],
    "rival": ["Speedy Sora", "the Rocket Twins", "Turbo Taro", "a show-off hero"],
}


# ---------- PICTURES ----------
def background(width, height):
    """A winter city at dusk under the quest map: a pink sky, the skyline with lit windows, and falling snow."""
    buildings = []
    x, i = 0, 0
    while x < width:
        w = 34 + (i * 17) % 30
        h = 46 + (i * 29) % 50
        top = height - h
        buildings.append(f'<rect x="{x}" y="{top}" width="{w - 4}" height="{h}" fill="#2a2152"/>')
        for wy in range(top + 8, height - 8, 12):
            for wx in range(x + 6, x + w - 10, 10):
                if (wx * 7 + wy * 3 + i) % 5 < 2:
                    buildings.append(f'<rect x="{wx}" y="{wy}" width="4" height="5" fill="#fde68a" opacity=".55"/>')
        x += w
        i += 1
    snow = "".join(f'<circle cx="{(i * 53) % width}" cy="{(i * 31 + i * i) % (height - 40)}" r="{1.2 + (i % 3) * 0.5}" '
                   f'fill="#fff" opacity="{0.35 + (i % 4) * 0.12:.2f}"/>' for i in range(34))
    return (f'<rect width="{width}" height="{height}" rx="16" fill="#3b2a6b"/>'
            f'<ellipse cx="{width * 0.5:.0f}" cy="{height:.0f}" rx="{width * 0.6:.0f}" ry="{height * 0.6:.0f}" '
            'fill="#f472b6" opacity=".22"/>'
            f'<circle cx="{width * 0.18:.0f}" cy="34" r="16" fill="#fef3c7" opacity=".85"/>'
            f'<g opacity=".9">{"".join(buildings)}</g>' + snow)


def destination(x, y):
    """The villain's dark tower on a floating rock, centered on x - 46 like the pirates' island."""
    x -= 46
    return (f'<ellipse cx="{x}" cy="{y + 6}" rx="44" ry="12" fill="#1e1b4b"/>'
            f'<path d="M{x - 40} {y + 6} Q{x} {y + 40} {x + 40} {y + 6} Z" fill="#312e81"/>'
            f'<rect x="{x - 20}" y="{y - 46}" width="40" height="52" fill="#4c1d95"/>'
            f'<rect x="{x - 34}" y="{y - 22}" width="16" height="28" fill="#5b21b6"/>'
            f'<rect x="{x + 18}" y="{y - 22}" width="16" height="28" fill="#5b21b6"/>'
            f'<path d="M{x - 24} {y - 46} L{x} {y - 74} L{x + 24} {y - 46} Z" fill="#7c3aed"/>'
            f'<path d="M{x - 37} {y - 22} L{x - 26} {y - 36} L{x - 15} {y - 22} Z M{x + 15} {y - 22} L{x + 26} {y - 36} '
            f'L{x + 37} {y - 22} Z" fill="#7c3aed"/>'
            f'<rect x="{x - 6}" y="{y - 30}" width="12" height="14" rx="6" fill="#facc15" opacity=".8"/>'
            f'<rect x="{x - 8}" y="{y - 8}" width="16" height="14" rx="8" fill="#1e1b4b"/>'
            f'<path d="M{x + 30} {y - 60} L{x + 24} {y - 48} L{x + 30} {y - 48} L{x + 25} {y - 36}" stroke="#fde047" '
            'stroke-width="2.5" fill="none"/>')


def vehicle(x, y, captain_art, scale=1.0):
    """The captain riding Kumo's cloud with a sparkly trail; x is its middle, y its top."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({scale})">'
            '<path d="M-40 52 Q-58 46 -74 52" stroke="#fbcfe8" stroke-width="5" fill="none" stroke-linecap="round" opacity=".7"/>'
            '<path d="M-40 60 Q-56 58 -68 64" stroke="#bae6fd" stroke-width="4" fill="none" stroke-linecap="round" opacity=".6"/>'
            + _sparkle(-62, 40, 5, "#fde68a") + _sparkle(-78, 58, 4, "#fff") +
            f'<g transform="translate(-18 -4) scale(.3)">{captain_art}</g>'
            '<g fill="#f8fafc"><circle cx="-24" cy="52" r="12"/><circle cx="-4" cy="46" r="15"/><circle cx="18" cy="50" r="13"/>'
            '<circle cx="34" cy="56" r="9"/><ellipse cx="2" cy="60" rx="38" ry="9"/></g>'
            '<g fill="#e2e8f0"><ellipse cx="2" cy="64" rx="30" ry="4"/></g>'
            '<ellipse cx="10" cy="52" rx="2" ry="2.5" fill="#1e293b"/><ellipse cx="22" cy="52" rx="2" ry="2.5" fill="#1e293b"/>'
            '<path d="M14 57 Q16 59 18 57" stroke="#475569" stroke-width="1.2" fill="none"/>'
            '</g>')


STOP_DONE, STOP_AHEAD, STOP_DETOUR = "#f9a8d4", "#ffffff55", "#ff6b6b"
ROUTE_LINE = "#fbcfe8"


def route_stop(x, y, reached):
    """A won quest on the home page's road to the treat: a little gem."""
    fill, edge = ("#f472b6", "#fde68a") if reached else ("#3b3470", "#5b5596")
    return (f'<path d="M{x:.0f} {y - 10:.0f} L{x + 9:.0f} {y - 2:.0f} L{x:.0f} {y + 10:.0f} L{x - 9:.0f} {y - 2:.0f} Z" '
            f'fill="{fill}" stroke="{edge}" stroke-width="2"/>')


def route_goal(x, y):
    """The Hero Crystal at the end of the road."""
    return (f'<circle cx="{x:.0f}" cy="{y - 4:.0f}" r="26" fill="#a5f3fc" opacity=".25"/>'
            f'<path d="M{x - 16:.0f} {y - 12:.0f} L{x - 8:.0f} {y - 22:.0f} L{x + 8:.0f} {y - 22:.0f} L{x + 16:.0f} {y - 12:.0f} '
            f'L{x:.0f} {y + 14:.0f} Z" fill="#67e8f9" stroke="#0891b2" stroke-width="2"/>'
            f'<path d="M{x - 16:.0f} {y - 12:.0f} H{x + 16:.0f} M{x - 8:.0f} {y - 22:.0f} L{x:.0f} {y + 14:.0f} '
            f'M{x + 8:.0f} {y - 22:.0f} L{x:.0f} {y + 14:.0f}" stroke="#0891b2" stroke-width="1.5" fill="none"/>'
            + _sparkle(x + 18, y - 24, 5, "#fff"))

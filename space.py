"""Story theme: an original rocket crew flies across space to a far planet and fights the boss there.

Same names as pirates.py (see story.py for the engine). Characters are drawn as SVG in a 120 x 160 box,
standing at y = 150.
"""
import math

from story_art import PROPS, SHADOW, angry_eyes, person_art

ID = "space"
TITLE = "Space"
EMOJI = "🚀"
GAME = "mission"                # "New mission", "3 missions won"
GAME_LONG = "space mission"     # in the email to the parent
START = "🚀 Blast off"
HOME_CTA = "Blast off! 🚀"
VERB = "Fly"                    # "Fly up toward the Ring Planet"
ROUTE_EMOJI = "🚀"
COIN = "🪐"                     # wins toward the treat
GOAL = "the golden star"


def _star(cx, cy, r, fill, stroke=""):
    """A five-pointed star centered on (cx, cy)."""
    points = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        points.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    extra = f' stroke="{stroke}" stroke-width="1.5"' if stroke else ""
    return f'<polygon points="{" ".join(points)}" fill="{fill}"{extra}/>'


# ---------- THE CREW ----------
_BOLT = ('<ellipse cx="60" cy="152" rx="30" ry="5" fill="rgba(0,0,0,.18)"/>'
         '<rect x="46" y="118" width="11" height="26" rx="4" fill="#94a3b8"/><rect x="63" y="118" width="11" height="26" rx="4" fill="#94a3b8"/>'
         '<rect x="42" y="142" width="18" height="8" rx="4" fill="#475569"/><rect x="60" y="142" width="18" height="8" rx="4" fill="#475569"/>'
         '<path d="M38 100 Q28 108 28 120" stroke="#94a3b8" stroke-width="7" stroke-linecap="round" fill="none"/>'
         '<circle cx="28" cy="123" r="5" fill="#475569"/>'
         '<rect x="36" y="92" width="48" height="32" rx="8" fill="#38bdf8"/>'
         '<rect x="46" y="100" width="28" height="14" rx="3" fill="#0c4a6e"/>'
         '<circle cx="53" cy="107" r="3" fill="#facc15"/><circle cx="62" cy="107" r="3" fill="#4ade80"/>'
         '<circle cx="71" cy="107" r="3" fill="#f87171"/>'
         '<path d="M82 100 Q92 106 93 116" stroke="#94a3b8" stroke-width="7" stroke-linecap="round" fill="none"/>'
         + PROPS["wrench"] + '<circle cx="93" cy="118" r="5" fill="#475569"/>'
         '<rect x="54" y="84" width="12" height="10" fill="#64748b"/>'
         '<path d="M60 36 V22" stroke="#94a3b8" stroke-width="3"/><circle cx="60" cy="20" r="5" fill="#f87171"/>'
         '<circle cx="26" cy="62" r="5" fill="#94a3b8"/><circle cx="94" cy="62" r="5" fill="#94a3b8"/>'
         '<rect x="28" y="36" width="64" height="52" rx="14" fill="#e2e8f0" stroke="#94a3b8" stroke-width="3"/>'
         '<rect x="36" y="46" width="48" height="32" rx="8" fill="#0f172a"/>'
         '<ellipse cx="50" cy="60" rx="5" ry="7" fill="#67e8f9"/><ellipse cx="70" cy="60" rx="5" ry="7" fill="#67e8f9"/>'
         '<circle cx="52" cy="57" r="1.8" fill="#fff"/><circle cx="72" cy="57" r="1.8" fill="#fff"/>'
         '<path d="M52 70 Q60 76 68 70" stroke="#67e8f9" stroke-width="2.5" fill="none" stroke-linecap="round"/>'
         '<ellipse cx="42" cy="71" rx="3" ry="2" fill="#f9a8d4"/><ellipse cx="78" cy="71" rx="3" ry="2" fill="#f9a8d4"/>')

# id: (full name, short name, job, power, look)
CREW = {
    "nova": ("Captain Nova Sparks", "Nova", "Captain", "Her star wand lights up the darkest corners of space.",
             dict(skin="brown", hair="#2b1b3a", cut="buns", eyes="#8b5cf6", shirt="#f5f7ff", pants="#5b6cff",
                  boots="#5b6cff", belt="#5b6cff", buckle="#ffd54f", badge="#ffd54f", hat="helmet",
                  hat_color="#c7d2fe", prop="star_wand", grin=True)),
    "orion": ("Orion Vega", "Orion", "Pilot", "Can fly through an asteroid field with one hand on his snack.",
              dict(skin="light", hair="#c0602a", cut="swoop", eyes="#2563eb", shirt="#fb923c", pants="#33415c",
                   hat="headset", hat_color="#fb923c", prop="joystick", freckles=True)),
    "stardust": ("Stardust", "Stardust", "Navigator, space unicorn", "Her horn glows toward home, wherever she is.",
                 dict(skin="#fffaf5", hair="#ff8fc8", cut="mane", hair_back=True, ears="#fffaf5", ear_style="pony",
                      tail="#ff8fc8", tail_tip="#ffd54f", eyes="#7c4dff", shirt="#7fd3ff", pants="#a78bfa",
                      boots="#a78bfa", hat="horn", hat_color="#ffd54f", prop="starmap", grin=True)),
    "zib": ("Zib", "Zib", "Scientist from Planet Blip", "Her scanner can find anything, even lost socks.",
            dict(skin="#8fe388", hair="#8fe388", eyes="#6a2bd9", shirt="#6a2bd9", pants="#2b2b4a",
                 hat="antennae", hat_color="#c4f5a8", prop="scanner", grin=True)),
    "mochi": ("Mochi", "Mochi", "Radio officer, moon bunny", "Her long ears hear messages from across the galaxy.",
              dict(skin="#fffdfb", hair="#fffdfb", cut="tuft", ears="#fffdfb", ear_style="bunny", eyes="#e05a8a",
                   shirt="#a78bfa", pants="#6d5bd0", prop="radio")),
    "bolt": ("B0-LT", "Bolt", "Engineer robot", "Fixes any engine in ten seconds flat.", _BOLT),
}
DEFAULT_CAPTAIN = "nova"


def crew_art(crew_id: str) -> str:
    """The SVG pieces of one crew member, in the 120 x 160 box."""
    return person_art(CREW.get(crew_id, CREW[DEFAULT_CAPTAIN])[4])


# ---------- THE VILLAINS ----------
_SQUID_ARMS = "".join(
    f'<path d="M{x} 90 Q{x - 8 + i * 4} 120 {x + (10 if i % 2 else -6)} 148" stroke="#22d3ee" stroke-opacity=".3" '
    f'stroke-width="14" fill="none" stroke-linecap="round"/>'
    f'<path d="M{x} 90 Q{x - 8 + i * 4} 120 {x + (10 if i % 2 else -6)} 148" stroke="#22d3ee" '
    f'stroke-width="6" fill="none" stroke-linecap="round"/>' for i, x in enumerate((38, 50, 62, 74, 86)))

# (name, what they do, art)
VILLAINS = [
    ("Queen Nebulina", "Hides the stars inside her cloudy cape.", SHADOW +
     '<g fill="#7b4fd6"><circle cx="38" cy="128" r="20"/><circle cx="60" cy="124" r="24"/><circle cx="82" cy="128" r="20"/>'
     '<circle cx="46" cy="104" r="18"/><circle cx="74" cy="104" r="18"/></g>'
     '<g fill="#c08bff" opacity=".7"><circle cx="50" cy="134" r="10"/><circle cx="78" cy="116" r="8"/></g>'
     '<g fill="#fff"><circle cx="40" cy="120" r="2"/><circle cx="70" cy="138" r="2"/><circle cx="86" cy="110" r="1.6"/>'
     '<circle cx="56" cy="110" r="1.6"/></g>'
     '<circle cx="60" cy="64" r="24" fill="#e3d4ff"/>' + angry_eyes(64, 51, 69, "#ff7af5") +
     '<path d="M52 77 Q60 73 68 77" stroke="#5b2a8a" stroke-width="3" fill="none"/>'
     + _star(42, 40, 8, "#fde047") + _star(60, 30, 11, "#fde047") + _star(78, 40, 8, "#fde047")),
    ("Glitchbot", "A robot that scrambles the numbers on every screen.", SHADOW +
     '<rect x="44" y="120" width="12" height="28" fill="#4b5563"/><rect x="64" y="120" width="12" height="28" fill="#4b5563"/>'
     '<path d="M30 100 L16 120 M90 100 L104 120" stroke="#4b5563" stroke-width="6" stroke-linecap="round"/>'
     '<path d="M10 118 L16 126 L22 118 M98 118 L104 126 L110 118" stroke="#9ca3af" stroke-width="3" fill="none"/>'
     '<rect x="30" y="90" width="60" height="34" rx="6" fill="#b91c1c"/>'
     '<circle cx="44" cy="106" r="4" fill="#fde047"/><circle cx="58" cy="106" r="4" fill="#22d3ee"/>'
     '<rect x="66" y="100" width="16" height="12" rx="2" fill="#1f2937"/>'
     '<path d="M60 28 V14" stroke="#9ca3af" stroke-width="3"/><circle cx="60" cy="12" r="5" fill="#22d3ee"/>'
     '<rect x="24" y="28" width="72" height="58" rx="8" fill="#1f2937" stroke="#9ca3af" stroke-width="4"/>'
     '<rect x="32" y="36" width="56" height="42" rx="4" fill="#0f172a"/>'
     '<path d="M38 44 L52 49 M82 44 L68 49" stroke="#ff3b30" stroke-width="3"/>'
     '<rect x="41" y="50" width="10" height="8" fill="#ff3b30"/><rect x="69" y="50" width="10" height="8" fill="#ff3b30"/>'
     '<path d="M42 70 l6 -4 l6 4 l6 -4 l6 4 l6 -4" stroke="#ff3b30" stroke-width="3" fill="none"/>'
     '<rect x="88" y="42" width="16" height="4" fill="#22d3ee"/><rect x="14" y="62" width="14" height="4" fill="#f0abfc"/>'
     '<rect x="92" y="70" width="8" height="3" fill="#f0abfc"/>'),
    ("Captain Crater", "A moon-rock brute who stomps space dust everywhere.", SHADOW +
     '<ellipse cx="42" cy="146" rx="13" ry="6" fill="#6b7280"/><ellipse cx="78" cy="146" rx="13" ry="6" fill="#6b7280"/>'
     '<ellipse cx="16" cy="104" rx="10" ry="12" fill="#8b929c"/><ellipse cx="104" cy="104" rx="10" ry="12" fill="#8b929c"/>'
     '<path d="M22 142 Q14 92 32 68 Q38 38 62 36 Q92 36 98 70 Q110 100 98 142 Z" fill="#9ca3af"/>'
     '<g fill="#7b828c"><ellipse cx="40" cy="116" rx="8" ry="6"/><ellipse cx="80" cy="124" rx="10" ry="7"/>'
     '<ellipse cx="62" cy="134" rx="6" ry="4"/><ellipse cx="86" cy="96" rx="5" ry="4"/></g>'
     + angry_eyes(72, 48, 74, "#fb923c") +
     '<path d="M44 92 Q60 84 76 92 Z" fill="#374151"/><path d="M50 89 v4 M58 87 v5 M66 87 v5 M72 89 v4" stroke="#fff" stroke-width="2"/>'
     '<path d="M36 46 Q62 22 90 46 Q62 38 36 46 Z" fill="#1f2937"/>' + _star(62, 38, 5, "#fde047")),
    ("The Void Squid", "Floats in the dark and grabs rockets with glowing arms.", SHADOW + _SQUID_ARMS +
     '<path d="M38 30 L20 48 L36 52 Z M82 30 L100 48 L84 52 Z" fill="#312e81"/>'
     '<path d="M60 6 Q94 40 88 94 L32 94 Q26 40 60 6 Z" fill="#1e1b4b"/>'
     '<g fill="#22d3ee" opacity=".8"><circle cx="48" cy="40" r="3"/><circle cx="70" cy="34" r="2.5"/>'
     '<circle cx="60" cy="50" r="2"/><circle cx="76" cy="54" r="3"/></g>'
     + angry_eyes(74, 48, 72, "#22d3ee") +
     '<path d="M52 86 Q60 82 68 86" stroke="#22d3ee" stroke-width="2.5" fill="none"/>'),
    ("Countess Comet", "Zooms by and steals your rocket fuel.", SHADOW +
     '<path d="M36 96 Q14 130 22 148 L42 140 Z M84 96 Q106 130 98 148 L78 140 Z" fill="#7c2d12"/>'
     '<path d="M34 148 Q38 100 60 94 Q82 100 86 148 Z" fill="#1e3a8a"/>'
     '<g fill="#fde047"><circle cx="48" cy="126" r="2"/><circle cx="70" cy="136" r="2"/><circle cx="62" cy="114" r="1.6"/></g>'
     '<path d="M34 66 Q28 30 60 28 Q82 26 114 12 Q98 30 116 34 Q96 40 108 52 Q90 48 88 66 Z" fill="#f97316"/>'
     '<path d="M44 46 Q60 34 82 32 Q100 28 108 22 Q96 36 102 42 Q88 42 86 54 Z" fill="#fde047"/>'
     '<circle cx="60" cy="68" r="24" fill="#93c5fd"/>' + angry_eyes(68, 51, 69, "#fde047") +
     '<path d="M52 80 Q60 84 70 78" stroke="#1e3a8a" stroke-width="3" fill="none"/>'),
    ("Blorb", "A hungry slime who eats space stations for breakfast.", SHADOW +
     '<path d="M18 146 Q14 70 60 52 Q106 70 102 146 Q94 138 88 148 Q80 136 72 148 Q64 138 56 148 Q48 136 40 148 '
     'Q32 138 26 148 Z" fill="#65d46e"/>'
     '<ellipse cx="40" cy="80" rx="8" ry="12" fill="#b9f5bd" opacity=".7"/>'
     '<rect x="72" y="120" width="12" height="7" rx="1" fill="#9ca3af" transform="rotate(20 78 123)"/>'
     '<circle cx="34" cy="126" r="4" fill="#fde047" opacity=".8"/>'
     + angry_eyes(86, 48, 72, "#fff") +
     '<path d="M42 102 Q60 126 78 102 Z" fill="#14532d"/><path d="M52 110 Q60 120 68 110 Z" fill="#f472b6"/>'
     '<path d="M30 62 Q24 50 30 44 M90 62 Q96 50 90 44" stroke="#65d46e" stroke-width="5" fill="none" stroke-linecap="round"/>'),
    ("Doctor Darkstar", "A sneaky scientist with a black hole in her pocket.", SHADOW +
     '<path d="M30 148 Q32 90 60 86 Q88 90 90 148 Z" fill="#3b0764"/>'
     '<path d="M28 82 Q26 30 60 26 Q94 30 92 82 Q60 98 28 82 Z" fill="#581c87"/>'
     '<circle cx="60" cy="66" r="22" fill="#d6c7b8"/>'
     '<path d="M40 50 L56 56 M80 50 L64 56" stroke="#1b1b2b" stroke-width="3.5" stroke-linecap="round"/>'
     '<circle cx="50" cy="63" r="8" fill="#a3e635" stroke="#1f2937" stroke-width="3"/>'
     '<circle cx="70" cy="63" r="8" fill="#a3e635" stroke="#1f2937" stroke-width="3"/>'
     '<path d="M58 63 h4" stroke="#1f2937" stroke-width="3"/>'
     '<path d="M50 77 Q60 85 70 77" stroke="#3b0764" stroke-width="3" fill="none"/>'
     '<circle cx="98" cy="112" r="15" fill="#0b0b1a" stroke="#a855f7" stroke-width="3"/>'
     '<path d="M87 112 Q98 99 109 112 Q98 125 89 114" stroke="#c084fc" stroke-width="2" fill="none"/>'
     '<circle cx="86" cy="126" r="5" fill="#d6c7b8"/>'),
    ("Magnetra", "Pulls rockets off course with her giant magnet.", SHADOW +
     '<rect x="47" y="120" width="11" height="28" rx="5" fill="#64748b"/><rect x="62" y="120" width="11" height="28" rx="5" fill="#64748b"/>'
     '<path d="M38 96 Q60 86 82 96 L86 126 Q60 132 34 126 Z" fill="#cbd5e1"/>'
     '<path d="M36 114 L84 114 L85 120 L35 120 Z" fill="#dc2626"/>'
     '<path d="M86 102 Q106 102 106 115 Q106 128 86 128" stroke="#dc2626" stroke-width="7" fill="none"/>'
     '<rect x="80" y="98" width="8" height="8" fill="#e5e7eb"/><rect x="80" y="124" width="8" height="8" fill="#e5e7eb"/>'
     '<path d="M24 82 V50 Q24 20 60 20 Q96 20 96 50 V82 H80 V52 Q80 36 60 36 Q40 36 40 52 V82 Z" fill="#dc2626"/>'
     '<rect x="24" y="72" width="16" height="12" fill="#e5e7eb"/><rect x="80" y="72" width="16" height="12" fill="#e5e7eb"/>'
     '<circle cx="60" cy="64" r="21" fill="#f5c6a5"/>' + angry_eyes(64, 51, 69, "#60a5fa") +
     '<path d="M52 76 Q60 72 68 76" stroke="#7f1d1d" stroke-width="3" fill="none"/>'
     '<path d="M12 40 l6 6 l-4 2 l6 6 M108 40 l-6 6 l4 2 l-6 6" stroke="#facc15" stroke-width="2.5" fill="none"/>'),
]


# ---------- THE STORY ----------
# {captain}, {mate}, {friend}: crew names; {boss}; {port}: where it starts; {treasure}; {island}: where it ends.
# Each quest is a whole storyline: how it starts, a twist halfway, the arrival, and the happy ending.
QUESTS = [
    dict(intro="{captain}'s crew blasts off from {port}. {mate} finds a star map: {boss} has hidden {treasure} on {island}.",
         twist="Halfway there, a little satellite beeps a message. The treasure is in a cave under {island}'s biggest crater!",
         arrive="Touchdown! {island} glows below, and {boss} is guarding {treasure}.",
         win="{boss} zooms away into space! The crew finds {treasure} in the biggest crater."),
    dict(intro="Oh no! {boss} has captured {friend} and flown off to {island}. {captain}'s crew blasts off from {port} to the rescue.",
         twist="The radio crackles. It's {friend}: \"I'm stuck in a bubble cage on {island}. Hurry!\"",
         arrive="There's {island}! {friend} is waving from a bubble cage, and {boss} is floating right in front of it.",
         win="{boss} drops the cage key and flies off. {friend} is free, and the whole crew flies home cheering."),
    dict(intro="The Great Comet Race starts at {port}! The first rocket to touch the flag on {island} wins {treasure}. {boss} is racing too, and cheats.",
         twist="{boss}'s rocket swoops past and sprays space glitter on the windows! They're catching up!",
         arrive="The finish flag on {island} is in sight, and {boss} is right beside you. It's a race to the end!",
         win="Beep beep! {captain} touches the flag first. The crew wins the Great Comet Race and {treasure}!"),
    dict(intro="{boss} has stolen all the stars from the sky over {port}! Only {treasure} from {island} can light them up again.",
         twist="The sky behind the rocket is getting darker and darker. {mate} says the crew has to hurry!",
         arrive="{island} is dark and spooky. {boss} holds {treasure} up high, laughing.",
         win="{boss} drops {treasure}! It flashes bright, and every star over {port} twinkles again."),
    dict(intro="A baby alien sneaked onto the rocket at {port}! It needs to get home to its family on {island}, but {boss} wants to keep it.",
         twist="The baby alien points at the star map and giggles. It can see {island}!",
         arrive="There's {island}! The baby's family is waving, but {boss} is blocking the landing pad.",
         win="{boss} gives up and flies away. The baby alien hugs its family, and they give the crew {treasure} to say thank you."),
]

# (name, what you see, its own trouble)
PLACES = [
    ("the Rainbow Nebula", "Clouds of every color swirl past the windows.",
     "The colors are so bright that every screen goes fuzzy. Solve this to reset them."),
    ("the Ring Planet", "Ice rings sparkle around it like a giant hula hoop.",
     "Chunks of ring ice drift in the way. Work out a safe path through."),
    ("the Candy Comet", "The comet's tail smells like cotton candy.",
     "The sticky comet tail glues the rocket in place! Solve this to break free."),
    ("the Moon Market", "Aliens sell moon cheese and glowing balloons.",
     "A shopkeeper mixes up your space coins. Work out what you're owed."),
    ("the Crystal Moon", "Giant crystals hum a soft song.",
     "A crystal door only opens for the right number."),
    ("the Robot Planet", "Robots wave hello with their spinning arms.",
     "The robot guard beeps: \"Password, please!\" Solve it to pass."),
    ("the Space Zoo", "Space whales and star kittens float in giant bubbles.",
     "A star kitten sneaks into the engine room! Solve this to coax it out."),
    ("Jelly Moon", "The whole moon wobbles like jelly.",
     "The rocket sinks into the jelly! Work this out to bounce free."),
    ("the Old Space Station", "Lights blink on and off in the empty hallways.",
     "The airlock is stuck shut. Enter the right code."),
    ("the Volcano Moon", "Lava fountains shoot up like fireworks.",
     "Lava rocks are flying! Work out the safe path."),
    ("the Star Nursery", "Baby stars twinkle and giggle.",
     "A baby star got lost. Count the way back to its family."),
    ("the Asteroid Belt", "Giant space rocks tumble slowly by.",
     "A huge asteroid is heading straight for you! Steer with the right number."),
    ("the Black Hole's Edge", "Light swirls around a big dark circle.",
     "The black hole is pulling the rocket in! Solve this fast for full power."),
    ("the Comet Highway", "Comets zoom past like cars on a road.",
     "Traffic jam! The comet cop wants the right toll number."),
    ("Planet Fizz", "It rains bubbles here, and they pop like soda.",
     "Bubbles stick all over the windows. Solve this to wipe them clean."),
    ("the Sun Gate", "A giant ring of sunlight glows ahead.",
     "The Sun Gate keeper asks a riddle in a booming voice."),
    ("the Floating Library", "Books orbit a tall tower like little moons.",
     "A book flies off with the star map inside! Solve this to catch it."),
]

# Trouble on the way: the problem is how the crew gets past it.
TROUBLES = [
    # space weather
    "A solar storm shakes the rocket! Solve this to keep the shields up.",
    "A meteor shower pings off the rocket like hail. Work this out to dodge the big ones.",
    "Space dust covers the windows. {mate} needs a number to steer by.",
    "A comet's tail sweeps over the rocket and everything goes sparkly. Solve this to see again.",
    "An ion storm makes everyone's hair stand straight up! Work this out to reset the power.",
    "A gravity wave flips the rocket upside down! Solve this to turn it right side up.",
    # space creatures
    "A giant space whale is napping across the path. It moves if you tell it the right number.",
    "Star jellyfish glow all around. Count your way through without a zap.",
    "Moon mice sneak aboard and nibble the snacks! Work this out to catch them.",
    "A space octopus grabs the rocket with all eight arms! Solve this to tickle it loose.",
    "A flock of comet birds wants to race. Win with the right answer.",
    "A grumpy space goat is chewing on the antenna. Solve this to make it stop.",
    "A baby space dragon follows the rocket, sneezing sparks. Work this out to calm it down.",
    # rocket trouble
    "The fuel gauge drops to empty! Work out how much fuel to pump.",
    "The engine goes sputter, sputter, pop! Fix it with this.",
    "A tiny crack appears in the window. Patch it fast!",
    "The gravity switch breaks and everyone floats to the ceiling! Solve this to fix it.",
    "The autopilot starts singing silly songs and won't steer. Reset it with the right number.",
    "The radio only plays static. Solve this to tune it.",
    "The snack machine is shooting space pudding everywhere! Work this out to stop it.",
    # crew trouble
    "{mate} floats out of their seat in zero gravity! Work this out to pull them back.",
    "All the snacks float away! Solve this to grab them before they reach the engine.",
    "{captain} has the space hiccups, and every hiccup bumps the steering. Solve this to fly straight.",
    "{mate}'s helmet fogs up. Work out the number on the control panel for them.",
    "{mate} pressed the wrong button and turned all the lights purple. Solve this to switch them back.",
    # rivals and enemies
    "{boss}'s robot drones zoom in and beep a coded message. Crack it!",
    "A rival rocket pulls up beside you and challenges you to a math race.",
    "Space pirates want a toll to pass. Work out the right amount.",
    "The space police ask for the secret password. Work it out fast.",
    "{boss}'s spy camera is floating outside the window. Solve this to shoo it away.",
    # puzzles and locks
    "A supply pod floats by, locked with a number code.",
    "Mission control sends a puzzle. Solve it to unlock the next part of the map.",
    "An alien puzzle box blinks on the dashboard. What's inside?",
    "The star map has a riddle on the back. Solve it to read the next clue.",
]

# A wrong answer: the trouble gets worse each time (level 1, 2, 3+) and the way gets a detour stop.
ESCALATE = [
    ["Uh oh, that made it worse!", "Not quite, and the trouble is growing!",
     "Beep boop, wrong number! Things just got trickier."],
    ["Now it's really bad! Red lights are flashing everywhere.", "{mate} shouts: \"Hurry, Captain! It's getting worse!\"",
     "Oh no, it's twice as bad now!"],
    ["This is the wildest trouble the crew has ever seen! Everyone hold on!",
     "The rocket is spinning like a top! Even {boss} can hear the alarms.",
     "{mate} grabs the controls: \"One more try, Captain. We believe in you!\""],
]
DETOURS = [
    "The rocket drifts off course: a detour adds one more stop.",
    "An asteroid field blocks the way, so the rocket flies around it. One more stop.",
    "A solar wind pushes the rocket backwards. One more stop.",
    "{boss}'s drones chase the rocket off the map. One more stop.",
    "The rocket flies through the wrong wormhole. Oops! One more stop.",
    "A planet's gravity swings the rocket the wrong way. One more stop.",
    "The autopilot flies a big loop-de-loop. One more stop.",
    "The star map floats out the airlock, and the crew gets lost. One more stop.",
    "Sticky space goo slows the rocket to a crawl. One more stop.",
    "A moon gets in the way! Flying around it adds one more stop.",
    "The rocket runs low on fuel and stops at a space gas station. One more stop.",
    "A comet traffic jam means taking the long way around. One more stop.",
]
# A lucky route: one problem fewer.
LUCKIES = [
    "Zoom! A comet's tail tows the rocket right past {place}. You skip a problem!",
    "A shortcut wormhole opens near {place}. You pop out ahead and skip a problem!",
    "A strong solar wind gives the rocket a giant push. You skip a problem!",
    "A friendly space whale gives the rocket a ride on her back. You skip a problem!",
    "Friendly aliens pull the rocket ahead with a tractor beam. You skip a problem!",
    "Mission control finds a faster way past {place}. You skip a problem!",
    "{mate} uses the gravity of {place} like a slingshot. Whoosh! You skip a problem!",
    "A shooting star zips by, and the rocket rides its trail. You skip a problem!",
    "A glowing space crystal gives the engines a super boost. You skip a problem!",
    "A rainbow space bridge stretches out from {place}. It's a shortcut! You skip a problem!",
    "{boss}'s drones get lost and leave a clear path. You skip a problem!",
    "A flock of comet birds leads the rocket through a secret tunnel. You skip a problem!",
    "A space turtle shows {mate} a hidden shortcut. You skip a problem!",
    "The rocket catches a speedy star current past {place}. You skip a problem!",
    "A kind robot at {place} gives you a turbo button. Vroom! You skip a problem!",
]
CHEERS = ["Nice! The crew cheers and the rocket zooms on.", "That did it! Onward!",
          "{mate} gives a thumbs up. Full speed ahead!", "Perfect! The way is clear."]
BOSS_HITS = ["Zap! {boss} wobbles.", "Boing! {boss} bounces backwards.", "Kapow! {boss} spins around, dizzy."]
WEATHER = ["3, 2, 1, liftoff!", "The rocket rumbles and blasts into the sky.",
           "The stars twinkle as the engines roar.", "Mission control waves goodbye."]  # how each mission opens
PORTS = ["Moonbeam Base", "Starport Seven", "Rocket Ridge", "Cosmo Station"]
TREASURES = ["the Star Crystal", "the Golden Satellite", "the Moon Pearl", "the Comet Crown"]
ISLANDS = ["Planet Glimmer", "Planet Zoomba", "the Purple Planet", "Frostbite Moon"]
DIRECTIONS = ["up", "down", "left", "right"]


# Adventures: the other kind of route. The problem is how the crew wins it. A label starts lowercase (it's
# capitalized when shown). {place} is the route's place; {foe}, {aliens}, {monster}, {rock} come from CAST.
ADVENTURES = [
    dict(emoji="🪨", label="explore the asteroid {rock}",
         scene="The rocket lands on {rock}, a giant tumbling asteroid. Glowing crystals cover a door with a number lock.",
         worse=["The asteroid spins faster, and everyone gets dizzy!",
                "Little space rocks bounce off {captain}'s helmet. Bonk!"],
         win="The crystal door slides open: a cave full of shining space gems!",
         lucky="A friendly rock creature hands you a gem and points to a shortcut. You skip a problem!"),
    dict(emoji="🪐", label="land on {place} and explore",
         scene="The rocket lands on {place}. Wiggly purple plants are everywhere, and an ancient map stone has a puzzle.",
         worse=["The wiggly plants tickle everyone's feet!", "The ground starts to rumble!"],
         win="The map stone glows and shows a secret path through the stars!",
         lucky="The map stone is already glowing, and it shows a shortcut. You skip a problem!"),
    dict(emoji="👾", label="battle the {aliens}",
         scene="A swarm of {aliens} zooms in with their blasters glowing! Solve this to fire the space lasers.",
         worse=["Zap! A blast rocks the rocket!", "The {aliens} call for backup!", "A goo blast splats on the window!"],
         win="Pew pew! The {aliens} spin away into space, beeping angrily.",
         lucky="The {aliens} just wanted to say hi! They wave all their arms and fly off. You skip a problem!"),
    dict(emoji="🔫", label="laser duel {foe} on the moon",
         scene="{foe} challenges {captain} to a laser duel on the moon. Solve this to aim true!",
         worse=["{foe}'s laser zaps the moon dust right next to {captain}'s boots!", "{foe} hides behind a crater and giggles."],
         win="Zing! {captain}'s laser zaps the blaster right out of {foe}'s hand. {foe} stomps away grumbling.",
         lucky="{foe}'s blaster runs out of batteries, so {foe} gives up! You skip a problem!"),
    dict(emoji="🛸", label="dogfight {boss}'s drone fighters",
         scene="{boss}'s drone fighters swoop in for a space battle! Solve this to lock on.",
         worse=["A drone zips past and dents the wing!", "The drones fly loop-de-loops all around you!"],
         win="Kaboom! The last drone fizzles and floats away. The sky is clear!",
         lucky="The drones crash into each other. Oops! You skip a problem!"),
    dict(emoji="🧑‍🚀", label="go on a spacewalk to fix the antenna",
         scene="{captain} floats out of the airlock on a long rope. The broken antenna needs the right number.",
         worse=["The rope tangles, and {captain} spins like a top!", "A screw floats away into space!"],
         win="The antenna clicks into place and beeps a happy song. Beep boop!",
         lucky="A passing space robot fixes the antenna for you. You skip a problem!"),
    dict(emoji="🐉", label="wrestle the {monster}",
         scene="A giant {monster} wraps itself around the rocket and won't let go!",
         worse=["The {monster} squeezes, and the rocket groans!", "The {monster} licks the window. Ew!"],
         win="The {monster} lets go, burps out a little star, and flies away.",
         lucky="The {monster} falls asleep and lets go all by itself. You skip a problem!"),
    dict(emoji="🚙", label="race moon buggies against {foe}",
         scene="{foe} challenges {captain} to a moon-buggy race over the craters. Solve this to hit the turbo!",
         worse=["{foe} zooms ahead!", "Your buggy bounces into a crater. Boing!"],
         win="{captain} zooms over the finish line first! {foe} is still stuck in a crater.",
         lucky="{foe}'s buggy runs out of batteries at the starting line. You win and skip a problem!"),
    dict(emoji="🛰️", label="explore the abandoned alien spaceship",
         scene="The ghost ship's lights flicker on. A dusty robot butler blocks the door and asks a riddle.",
         worse=["The lights go out, and something squeaks in the dark!",
                "The robot butler beeps: \"Incorrect. Please try again.\""],
         win="The robot butler bows and opens the door to a room full of star maps!",
         lucky="The robot butler recognizes {captain} as a hero and lets everyone in. You skip a problem!"),
    dict(emoji="☄️", label="mine a comet for rocket fuel",
         scene="The crew lands on a speeding comet to collect icy rocket fuel. The fuel pump needs the right number.",
         worse=["The comet's tail sprays ice everywhere!", "The fuel pump sputters and squirts slush!"],
         win="The tanks fill up with sparkly comet fuel. Full power!",
         lucky="The comet's ice is already in perfect fuel chunks. Scoop, scoop! You skip a problem!"),
    dict(emoji="🆘", label="rescue a stranded alien family near {place}",
         scene="A tiny alien family waves from a broken saucer near {place}. Solve this to tow them to safety.",
         worse=["The tow rope slips!", "The saucer starts drifting toward a black hole!"],
         win="The alien family is safe! They give the crew a glowing thank-you crystal.",
         lucky="The alien family fixes their own saucer and waves goodbye. You skip a problem!"),
]
# The cast an adventure draws from. Lines may name the boss.
CAST = {
    "foe": ["Zorp the Bully", "a space pirate", "{boss}'s robot guard", "Captain Klaxon", "a grumpy moon troll"],
    "aliens": ["Blip-Blop aliens", "slime saucers", "Zorgling invaders", "goo-blaster goblins"],
    "monster": ["space octopus", "comet dragon", "moon worm", "star squid"],
    "rock": ["Big Rocky", "Asteroid X-7", "Pebble Prime", "the Space Potato"],
}


# ---------- PICTURES ----------
def background(width, height):
    """Deep space under the mission map: a faint nebula and stars."""
    stars = "".join(f'<circle cx="{(i * 73) % width}" cy="{(i * 37 + i * i) % height}" r="{1 + (i % 3) * 0.5}" '
                    f'fill="#fff" opacity="{0.35 + (i % 4) * 0.15:.2f}"/>' for i in range(40))
    return (f'<rect width="{width}" height="{height}" rx="16" fill="#141a3a"/>'
            f'<ellipse cx="{width * 0.3:.0f}" cy="{height * 0.3:.0f}" rx="90" ry="30" fill="#7b4fd6" opacity=".18"/>'
            f'<ellipse cx="{width * 0.7:.0f}" cy="{height * 0.75:.0f}" rx="70" ry="22" fill="#22d3ee" opacity=".1"/>'
            + stars)


def destination(x, y):
    """The far planet with a ring, centered on x - 46 like the pirates' island."""
    x -= 46
    cy = y - 6
    return (f'<g transform="rotate(-12 {x} {cy})">'
            f'<ellipse cx="{x}" cy="{cy}" rx="50" ry="10" fill="none" stroke="#fde68a" stroke-opacity=".45" stroke-width="4"/>'
            f'<circle cx="{x}" cy="{cy}" r="30" fill="#a78bfa"/>'
            f'<path d="M{x - 28} {cy - 6} Q{x} {cy - 16} {x + 28} {cy - 8}" stroke="#c4b5fd" stroke-width="6" fill="none"/>'
            f'<path d="M{x - 26} {cy + 12} Q{x} {cy + 4} {x + 27} {cy + 10}" stroke="#8b5cf6" stroke-width="5" fill="none"/>'
            f'<circle cx="{x - 10}" cy="{cy + 2}" r="4" fill="#8b5cf6"/>'
            f'<path d="M{x - 50} {cy} A50 10 0 0 0 {x + 50} {cy}" stroke="#fde68a" stroke-width="4" fill="none"/></g>')


def vehicle(x, y, captain_art, scale=1.0):
    """The rocket with the captain in a glass dome; x is its middle, y its top."""
    return (f'<g transform="translate({x:.1f} {y:.1f}) scale({scale})">'
            '<path d="M-44 50 L-68 42 L-60 50 L-68 58 Z" fill="#fb923c"/><path d="M-44 50 L-58 46 L-53 50 L-58 54 Z" fill="#fde047"/>'
            '<path d="M-30 40 L-42 24 L-14 38 Z M-30 60 L-42 76 L-14 62 Z" fill="#ef4444"/>'
            f'<g transform="translate(-18 3) scale(.3)">{captain_art}</g>'
            '<path d="M-44 38 H22 Q46 40 50 50 Q46 60 22 62 H-44 Z" fill="#e5e7eb" stroke="#94a3b8" stroke-width="2"/>'
            '<path d="M22 38 Q46 40 50 50 Q46 60 22 62 Z" fill="#ef4444"/>'
            '<circle cx="-26" cy="50" r="5" fill="#7dd3fc" stroke="#64748b" stroke-width="2"/>'
            '<ellipse cx="0" cy="28" rx="21" ry="25" fill="#bfe9ff" fill-opacity=".25" stroke="#e8f6ff" stroke-width="2"/>'
            '<path d="M-12 14 Q-8 8 -2 6" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round" opacity=".8"/>'
            '</g>')


STOP_DONE, STOP_AHEAD, STOP_DETOUR = "#fde68a", "#ffffff55", "#ff6b6b"
ROUTE_LINE = "#c7d2fe"


def route_stop(x, y, reached):
    """A won mission on the home page's road to the treat: a little planet."""
    return (f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{"#a78bfa" if reached else "#3b4475"}"/>'
            f'<ellipse cx="{x:.0f}" cy="{y:.0f}" rx="14" ry="3.5" fill="none" stroke="{"#fde68a" if reached else "#5b6496"}" '
            'stroke-width="2"/>')


def route_goal(x, y):
    """The golden star at the end of the road."""
    return f'<circle cx="{x:.0f}" cy="{y - 4:.0f}" r="26" fill="#fde047" opacity=".25"/>' + _star(x, y - 4, 20, "#fde047", "#e0a800")

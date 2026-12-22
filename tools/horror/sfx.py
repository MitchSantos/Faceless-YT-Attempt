"""Sound effects for Nightmare Minutes from ElevenLabs text-to-sound, kept in assets/horror/sfx and reused.
    python tools/horror/sfx.py            # makes the ones that are missing
The key is injected by the network proxy; nothing secret is stored here.
"""
import json
import sys
import urllib.request
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "assets/horror/sfx"
SFX = {
    "vhs_rewind": ("VHS tape rewinding inside a VCR: mechanical clunk, then a fast high-pitched whirring chatter that speeds up, "
                   "then a clunk as it stops. Dry, close, no music", 3.0, 0.7),
    "wolf_growl": ("A large wolf growling low and menacing, close, breathing, at night, dry recording, no music", 5.0, 0.6),
    "wolf_lunge": ("A wolf suddenly snarls and lunges at the camera with a loud vicious bark, close, no music", 2.0, 0.6),
    "wolf_calm": ("A large dog calmly sitting down on dry leaves and breathing softly, a quiet huff, no music", 4.0, 0.6),
    "paws": ("Heavy wolf paws padding slowly over dry leaves on a dirt path at night, no music, no voice", 6.0, 0.6),
    "walk_leaves": ("One person walking slowly on a dirt mountain path with dry leaves, straw sandals, steady steps, no music", 8.0, 0.6),
    "run_leaves": ("A person sprinting in panic through a forest path over dry leaves, heavy frightened breathing, no music", 4.0, 0.6),
    "body_fall": ("A person trips and falls hard onto a dirt path with leaves, a grunt, a paper lantern clatters, no music", 2.0, 0.6),
    "night_bamboo": ("Night ambience in a bamboo forest in the mountains: soft wind, creaking bamboo, distant owl, a few crickets, "
                     "no music", 14.0, 0.5),
    "loch_shore": ("Small waves lapping very gently on a stony lake shore, soft wind, vast and quiet, no birds, no music", 14.0, 0.5),
    "steps_shingle": ("One person walking slowly on wet sand and small stones by a lake, leather boots, no music", 8.0, 0.6),
    "slow_drips": ("Slow heavy water drops falling one by one onto stone just outside a window at night, very quiet, close, no music", 10.0, 0.7),
    "horse_breath": ("A large horse breathing out slowly and heavily through its nostrils, very close, wet, no music", 4.0, 0.7),
    "hearth": ("A small peat fire crackling softly in a stone fireplace, indoors, quiet, no music", 10.0, 0.6),
    "iron_bolt": ("A heavy old iron door bolt sliding shut and hitting home, close, indoors, no music", 2.0, 0.7),
    "water_out": ("Something heavy wading slowly out of shallow water onto wet stones, water pouring off it, night, no music", 6.0, 0.6),
    "night_plains": ("Warm tropical night on open grassland: crickets, a few frogs, soft wind through tall wet grass, no music", 14.0, 0.5),
    "grass_walk": ("One person walking steadily along a muddy dirt track through tall wet grass at night, boots, no music", 8.0, 0.6),
    "grass_run": ("One person hurrying along a muddy track through tall grass, heavy breathing, no music", 6.0, 0.6),
    "thunder_far": ("Very distant low rolling thunder over open plains, soft, no rain, no music", 8.0, 0.6),
    "porch_steps": ("Boots stepping up onto old wooden porch boards that creak, slow, close, no music", 4.0, 0.6),
    "dog_bark": ("A medium-sized farm dog barking loudly and furiously at something in the dark, close, no music", 5.0, 0.7),
    "dog_sleep": ("A sleeping dog breathing slowly on wooden boards, one soft sigh, quiet, no music", 5.0, 0.6),
    "bones_rattle": ("Dry sticks and hollow wooden pieces knocking softly together inside a burlap sack as it swings, slow, close, no music", 4.0, 0.7),
    "blade_wall": ("A long blade lifted off an iron nail on a wall, short metallic scrape, close, no music", 1.5, 0.7),
    "door_bar": ("A heavy wooden door closing and a wooden bar dropping into place, indoors, close, no music", 2.5, 0.7),
    "noon_field": ("Hot summer noon in an open wheat field: loud dry cicadas and grasshoppers, faint hot breeze through dry ripe wheat, no birds, no music", 14.0, 0.5),
    "wheat_brush": ("Dry ripe wheat stalks brushing and rustling as someone slowly walks through them, close, no music", 6.0, 0.6),
    "church_bell": ("One single deep strike of an old village church bell heard from across the fields, long natural decay, no music", 7.0, 0.7),
    "child_run": ("A barefoot child running fast on a dry dirt path, panting, dry grass brushing past, no music", 5.0, 0.6),
    "kitchen_clock": ("An old wooden wall clock ticking slowly in a silent farmhouse kitchen, close, no music", 10.0, 0.6),
    "cup_down": ("A ceramic cup set down slowly on a wooden table, single soft clink, close, no music", 1.5, 0.7),
    "blade_drag": ("A small curved iron blade sliding slowly through dry straw, one long soft scrape, close, no music", 3.0, 0.7),
    "marsh_night": ("Southern salt marsh at night: tree frogs, crickets, gentle water lapping under a wooden walkway, one far heron, no music", 14.0, 0.5),
    "walkway_steps": ("One person walking slowly on an old wooden boardwalk over water, boards creaking, close, no music", 6.0, 0.6),
    "curtain_wind": ("Soft night wind coming in through an open window, thin curtains flapping gently, an old shutter creaking, no music", 8.0, 0.6),
    "sill_climb": ("Something dragging itself slowly over a wooden window sill, long nails scratching dry wood, close, no music", 4.0, 0.7),
    "bed_slide": ("Someone quickly sliding off an old iron bed onto wooden floorboards, bed springs squeaking, cloth, close, no music", 2.0, 0.7),
    "bare_steps": ("Slow bare footsteps on creaking old floorboards, coming closer, then stopping, close, no music", 5.0, 0.7),
    "broom_drop": ("A wooden broom falling flat onto wooden floorboards, one clack and a small bounce, close, no music", 1.5, 0.7),
    "straw_pick": ("Dry straw pulled out of a broom one piece at a time, slow small crackles, very close, quiet, no music", 6.0, 0.7),
    "broom_kick": ("A foot kicking a wooden broom that skids and spins across floorboards, close, no music", 1.5, 0.7),
    "marsh_dawn": ("Early morning salt marsh: soft birdsong, a gentle breeze, water, peaceful, no music", 10.0, 0.5),
    "bed_creak": ("Old iron bed springs groaning slowly under a heavy weight settling on top, close, no music", 3.0, 0.7),
    "lamp_out": ("An oil lamp flame fluttering in a gust of wind and going out, soft puff, close, no music", 1.5, 0.7),
    "arctic_wind": ("Arctic night on the frozen sea: low steady wind over hard snow, very open and empty, faint ice creaking far away, no music", 14.0, 0.5),
    "snow_steps": ("A small child walking slowly on dry squeaky snow in soft boots, close, no music", 6.0, 0.7),
    "snow_run": ("A small child running fast on dry squeaky snow, panting, no music", 4.0, 0.7),
    "ice_hum": ("A low wordless lullaby hummed slowly by an old woman's voice, muffled as if from under water, eerie, distant, no instruments", 12.0, 0.5),
    "ice_groan": ("Thick sea ice singing and groaning, one long deep cracking tone travelling away, no music", 5.0, 0.6),
    "ice_knock": ("One single dull heavy knock from underneath thick ice, deep and muffled, short, no music", 1.0, 0.7),
    "mitt_knock": ("One single soft knock of a gloved hand on solid ice, close, short, no music", 0.8, 0.7),
    "hand_ice": ("A wet hand slapping flat against the underside of thick ice, muffled slap, then a slow wet squeak, close, no music", 3.0, 0.7),
    "stove_fire": ("A small iron wood stove burning quietly in a tiny cabin at night, soft crackle, wind outside, no music", 12.0, 0.5),
    "lid_knock": ("One single hollow knock on a thick wooden trapdoor from below, a little water sloshing, close, no music", 1.0, 0.7),
    "lid_lift": ("A heavy wooden hatch in a floor being pushed up slowly from below, wood scraping, water dripping, close, no music", 4.0, 0.7),
    "line_plop": ("A small ripple and a single drip in dark water at the bottom of an ice fishing hole, very quiet, close, no music", 3.0, 0.7),
    "hand_bell": ("One single slow ring of a small old bronze hand bell in open mountain air at night, clear, long lonely decay, no music", 4.0, 0.7),
    "hop_line": ("One single heavy thud: several stiff bodies landing at the same moment on a packed dirt road, cloth shoes, dull, close, no voice, no music", 1.0, 0.7),
    "hop_wood": ("One single heavy thud of two stiff feet landing together on old wooden floorboards, the boards creak once, close, no voice, no music", 1.2, 0.7),
    "mountain_night": ("High mountain gorge at night: slow wind, dripping mist, one far owl, very open and lonely, no crickets, no music", 14.0, 0.5),
    "paper_flutter": ("A strip of dry paper fluttering lightly in a small breeze, then hanging still, very close, quiet, no music", 3.0, 0.7),
    "inn_night": ("Old wooden inn at night: a candle flame, a beam creaking now and then, soft wind outside paper windows, no music", 12.0, 0.5),
    "candle_flare": ("A candle flame suddenly flaring up with a soft low whoosh, then burning with an uneasy flutter, close, no music", 2.0, 0.7),
    "board_drop": ("A thick old wooden board sliding down into two wooden slots in a door frame and hitting the floor, one solid knock, close, no music", 1.6, 0.7),
    "breath_in": ("One slow long dry sniff of air through the nose, very close to the microphone, cold and quiet, no voice, no music", 3.0, 0.7),
    "cloth_tilt": ("Stiff old heavy cloth creaking and rustling as something leans over slowly, very close, no music", 3.0, 0.7),
    "log_scratch": ("Long claws scratching slowly down the outside of an old log cabin wall, three slow scrapes with pauses, close, dry wood, no music", 5.0, 0.7),
    "claw_bed": ("One slow scrape of claws along the wooden footboard of an old bed, wood creaks softly, very close, quiet room, no music", 3.0, 0.7),
    "hatchet_floor": ("A hatchet swung down hard and biting into thick wooden floorboards, one solid thunk, then a quick scrabble of claws running away over wood, close, no voice, no music", 2.0, 0.7),
    "hounds_out": ("Three hound dogs barking and baying as they run away from a cabin over snow into a forest at night, getting further and further away, no voice, no music", 6.0, 0.6),
    "hollow_night": ("Cold winter night in a mountain forest: wind through bare trees, a branch creaking, one far owl, no insects, no music", 14.0, 0.5),
    "pot_simmer": ("A heavy iron pot of stew bubbling slowly over a wood fire, thick slow bubbles, close, no music", 6.0, 0.6),
    "snow_night": ("Open snowy plain at night in winter: soft steady wind over snow, very wide and quiet, no birds, no music", 14.0, 0.5),
    "many_steps": ("A long line of people walking quietly over deep snow in soft shoes, cloaks brushing, small lanterns creaking, no voices, no music", 10.0, 0.6),
    "gold_down": ("A heavy gold cup and a handful of old coins set down softly in snow, soft metallic clink, close, no music", 2.0, 0.7),
    "breath_cold": ("One person breathing out slowly through the mouth in freezing air, shaky, close, no voice, no music", 3.0, 0.7),
    "lanterns_out": ("Many small candle lanterns blown out at once by a sudden soft gust, then complete silence, no music", 2.0, 0.7),
    "latch_door": ("An old farmhouse door latch lifting and a heavy wooden door slowly creaking open, close, no music", 3.5, 0.7),
    "frog_pond": ("Many frogs croaking and crickets chirping around a village pond in Bengal on a warm humid night, steady, no voices, no music", 12.0, 0.6),
    "wet_steps": ("Slow bare wet feet walking on packed mud, four soft slapping steps, close, no voice, no music", 3.0, 0.7),
    "wood_bolt": ("A small hand touching an old wooden door bolt, soft wooden rattle and creak, very close, no music", 1.6, 0.7),
    "bangles": ("Two shell bangles clinking softly once as a woman's hand moves, very close, dry, no music", 1.2, 0.75),
    "sari_move": ("Soft cotton cloth brushing slowly past, a long skirt trailing over the ground, very close, no music", 2.5, 0.7),
    "frog_jump": ("One frog jumping from a leaf into still water, single small plop and ripples, close, quiet night, no music", 1.6, 0.7),
    "net_hush": ("A warm quiet room at night, far away crickets heard through a wooden shutter, very soft oil lamp flutter, no voices, no music", 10.0, 0.5),
    "hut_turn": ("A huge old log house creaking and groaning as it slowly turns round, heavy timber beams twisting under weight, deep wood creaks, then it settles, night outdoors, no music", 5.0, 0.6),
    "claw_step": ("One single enormous heavy footstep of a giant bird, claws digging into soft earth and dry leaves, a deep thud with a dry crunch, no music, no voice", 1.5, 0.6),
    "quern": ("Two old millstones grinding grain by hand, steady slow turning, stone on stone, inside a small wooden room, close, no music", 8.0, 0.6),
    "hooves_slow": ("One horse walking slowly on a soft dirt forest road, steady four beat hooves, light bridle jingle, passing close, no music, no voice", 6.0, 0.6),
    "hooves_run": ("One horse galloping past on a dirt forest road, fast heavy hooves, harness, no music, no voice", 6.0, 0.6),
    "car_rain": ("Inside an old 1950s car driving slowly at night in heavy rain: steady engine hum, rain drumming on the metal roof, no music, no voice", 14.0, 0.6),
    "car_idle": ("Inside an old 1950s car standing still at night, engine idling quietly, rain drumming on the metal roof, no music, no voice", 10.0, 0.6),
    "wipers": ("Old car windshield wipers seen from inside, slow rubber swish, back and forth, steady rhythm, close, no music, no voice", 6.0, 0.7),
    "car_door": ("An old heavy car door opening and then closing with a solid metal clunk, rain outside, close, no music, no voice", 3.0, 0.7),
    "car_brake": ("An old car braking on a wet road, tires hiss softly on water and stop, from inside, no crash, no music, no voice", 2.5, 0.7),
    "old_radio": ("A very old car radio between stations: soft static and a faint slow wordless hum far away, no clear words, no melody anyone could name", 10.0, 0.5),
    "rain_yard": ("Steady rain on grass and gravel in an old cemetery at night, water dripping from bare trees, wide and lonely, no thunder, no music", 14.0, 0.5),
    "gravel_walk": ("One old person walking slowly on a wet gravel path, small careful steps, close, no music, no voice", 8.0, 0.7),
    "iron_gate": ("An old iron cemetery gate creaking slowly open, one long rusty creak, night, no music, no voice", 3.0, 0.7),
    "wool_coat": ("A heavy wool coat being laid over something and smoothed down gently by hand, soft cloth, very close, no music, no voice", 3.0, 0.7),
    "dawn": ("Quiet mountain dawn: a few birds, light breeze, very calm, no music", 8.0, 0.5),
}


def make(name):
    text, dur, infl = SFX[name]
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128",
                                 data=json.dumps(dict(text=text, duration_seconds=dur, prompt_influence=infl)).encode(),
                                 headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    (OUT / f"{name}.mp3").write_bytes(urllib.request.urlopen(req, timeout=180).read())


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for n in (sys.argv[1:] or [k for k in SFX if not (OUT / f"{k}.mp3").exists()]):
        make(n)
        print(n, (OUT / f"{n}.mp3").stat().st_size)

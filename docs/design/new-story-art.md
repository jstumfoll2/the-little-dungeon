# Art for the new stories

This is the art drawn ahead of the stories planned in "The Little Dungeon: The Whole Storyline": Ruby's Quest, the Ink Shadow finale, the four Book Two stories and the Lost Baby Dragon. Each story can then be built on finished pictures. Sources:

- `art/src/saga_cast.py`: characters
- `art/src/saga_items.py`: clothing, items and effects
- `art/src/saga_scenes.py`: places

Everything is built by `art/build.py` like the rest of the art.

## Characters (`npc_*`, `monster_*`, 240x260 layers)

| Art name | Who | Moving parts |
|---|---|---|
| `npc_nurse_maud` | Ruby's nurse, castle kitchen | none |
| `npc_guard_tam` | castle guard | none |
| `npc_sir_dash` | the knight who says the dragon took Ruby | none |
| `npc_herald_pim` | Great Race herald | none (the trumpet stays at the lips) |
| `npc_knitter_nan` | Winter Market knitter | arm (needles and scarf) |
| `npc_tinker_dob`, `npc_lady_plume` | Pennywhistle suspects (red scarf, feather); the third, the mask, is Zig, whose mask has stars on it. The thief wears all three | none |
| `npc_grubnik` (alias `monster_grubnik`) | the Goblin King | arm (signpost sceptre) |
| `npc_snig` | Grubnik's nephew, the first dungeon's goblin (same brown tunic, head and ears) | arm (wave) |
| `npc_fox_cubs` | Rascal's cubs | tail |
| `monster_masked_thief` (alias `npc_rascal_disguised`) | Rascal in disguise | tail, arm (pie) |
| `npc_ink_shadow`, `monster_ink_shadow_big` | the Ink Shadow met face to face; floats | two wing layers (wispy arms) |
| `npc_page_sprite` | the Shadow after it gets its story; floats | two wing layers (paper flaps) |
| `npc_moon_wolf` (alias) | the Moon Wolf as a friend | tail |
| `npc_ruby` (alias) | Princess Ruby, using her hero-sized rig | hero rig |

Existing characters with tails or wings now have them as separate layers too:

- tails: Rascal, the wolves, the imp, the beavers
- wings: the bats and the fairy

### How moving parts work

`cast.rig()` takes optional `tail`, `arm` and `wings`, and writes them as their own layers:

- `tail`, `wing_left` and `wing_right` sit behind the body; `arm` sits over it.
- `Rigs.byArt` finds whichever layers a character has.

The whole figure sways as one, then each part swings about a fixed pivot:

| Part | Pivot (240x260 frame) | Fraction |
|---|---|---|
| tail | (168, 218) | (0.70, 0.84) |
| arm (shoulder) | (151, 161) | (0.63, 0.62) |
| left wing | (108, 117) | (0.45, 0.45) |
| right wing | (132, 117) | mirrored |

New art keeps to these pivots, so it will move over cleanly when layers are cropped and get a manifest with offsets and pivots.

Floating characters are listed in `ArtAliases.hovers`. They bob in the air, and their shadow stays on the ground and shrinks as they rise.

## Clothing (`gear_*` overlay and `item_*` icon)

| Gear | Slot |
|---|---|
| `woolly_hat`, `paper_crown` | HEAD |
| `snow_coat`, `race_bib` | BODY |
| `snow_boots` | FEET |

The race bib has a blank circle; the app draws the racer's number in it.

## Items (`item_*`)

`tapestry_thread`, `mural_card`, `letter_sign`, `berry_pie`, `red_scarf`, `thief_mask`, `gold_medal`, `friend_ribbon`, `gift_box`, `snowflake_charm`, `shadow_page`, `ball_cake`, `dragon_eggshell`, `yarn_ball`, `castle_key`.

- `letter_sign` has a blank picture spot and a blank letter spot, so one picture serves every letter.
- `mural_card` is the frame for the ordering puzzle.

Picture cards and keepsakes the stories hand the child:

| Art | Story use |
|---|---|
| `tapestry_castle`, `tapestry_dragon`, `tapestry_crown` | Ruby's Quest: the three remembered pictures put back into the torn tapestry |
| `tapestry_shadow` | What the mended tapestry then shows: a dark shape slipping down a crack |
| `story_blank`, `story_lonely`, `story_eating`, `story_friend` | Ink Shadow finale: the order puzzle (blank, lonely, ate the pages, met you) |
| `story_egg_snow`, `story_egg_hatch`, `story_dragon_home` | Lost Baby Dragon: the order puzzle (an egg in the snow, kept warm until it cracked, home with you) |
| `please_page`, `dragon_scale`, `lantern`, `kit_shell`, `tapestry_thread` | Finale: each friend's remembered picture (Baron, Wren, Pip, Kit, Ruby) |
| `plume_feather`, `red_scarf`, `thief_mask` | Rascal in Disguise: the three clues |
| `dragon_bed` | Lost Baby Dragon: the empty bed at camp |

The tapestry, Ink Shadow and egg cards are drawn by the story-order puzzle (`StoryOrderChallenge`): a story step lists its cards in the order things happened, the first few are laid out, and the child taps the one that comes next.

## Effects (`fx_*`, animated by `Effect(id, Motion)` in `ui/art/Effects.kt`)

| Effect | Motion |
|---|---|
| `ink_cloud` | DRIFT |
| `crack` | PULSE (finale: the crack under the castle on the map) |
| `ink_splash` | PULSE |
| `page_glow` | PULSE |
| `friend_beam` | PULSE |
| `sparkle_burst` | SPIN |
| `scorch_marks` | FLOAT |
| `confetti` | FALL |
| `heart_pop` | DRIFT |
| `snowfall` | FALL, tiled full screen |

## Places (`scene_*`, 1920x1080)

**New places:**

- `castle_whisperwood`
- `castle_kitchen`
- `undercroft`
- `tapestry_hall` (three empty torn spaces for the remembered pictures)
- `inkdeep`
- `storybook_ball`
- `goblin_hills`
- `goblin_throne`
- `bakery_cellars`
- `lake_race`
- `winter_market`
- `frost_hollow`

**Winter versions** of existing paintings: `camp_winter`, `lair_peak_winter`, `world_map_winter`.

**Map landmarks** are painted on `scene_world_map` at the spots the new locations should use:

| Place | Map spot |
|---|---|
| Castle Whisperwood | (0.27, 0.12) |
| Goblin Den | (0.09, 0.31) |
| Frost Hollow | (0.72, 0.11) |

The Undercroft, the Inkdeep and the Bakery Cellars are under places already on the map, and the race uses the lake.

## Review

A fresh reviewer that had not seen the art checked it for:

- layers poking through
- joints opening in the swing poses
- badly sized parts
- clipping
- style match with the existing art
- readability for a four-year-old

The review sheets and its report are in the project files under `art-review/pass3`.

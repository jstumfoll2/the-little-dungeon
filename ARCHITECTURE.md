# Architecture, as built

This describes the game as it is on `main` today. The architecture first proposed for it (a picture book called Dino
Valley, with Room, JSON content packs and a parent mode) is kept in
[`docs/archive/ARCHITECTURE-proposal.md`](docs/archive/ARCHITECTURE-proposal.md); most of it was never built. Why things are the way they are
is in [`PROJECT_DECISIONS.md`](PROJECT_DECISIONS.md). Known problems and what is planned are in
[`docs/review/improvement-plan.md`](docs/review/improvement-plan.md).

## The idea

A child walks across a kingdom, Whisperwood, choosing roads on a painted map. Towns have people with lives of their own; roads and dungeons
have puzzles and monsters; one story (an *arc*) pulls it together and ends in a lair where the boss can be beaten or befriended. Every
puzzle is practice for a skill (counting, numbers, adding, colors, patterns, letters, skip counting, tracing, memory, sorting, jigsaws), and the
game chooses puzzles from what the child has shown. There is no network, no account and no AI at run time.

## Two modules

```
:engine   pure Kotlin/JVM: every rule, all content, all words. No Android, so the compiler keeps UI out of the rules.
:app      Android + Jetpack Compose: drawing, sound, saving, the screens.
```

`:app` depends on `:engine`; never the other way. Engine tests run on the JVM in a few minutes (most of it the voice catalog check) and
need no phone. The app can only be compiled with the Android SDK, so the `Build` workflow (`.github/workflows/android.yml`) compiles it.

## The engine

Everything the child does happens in `rpg/run`:

- **`Journey`** is one adventure. It hands out a `Beat` (something to show: `Tell`, `Ask`, `Choose`, `Travel`, `Shop`, `Found`, `Roll`,
  `Night`, `Finale`) and takes back a `Reply` (`Next`, `Solved`, `Picked`, `Bought`, `Rolled`). Inside it is a queue of `JStep(beat, then)`;
  `then` says what to line up after the reply. The parts live in extension files that share its state: `JourneyTravel` (the map and roads),
  `JourneyTown` (people, shops, dialog), `JourneyBattle`, `JourneyPuzzles` (obstacles, costumes, rescues), `JourneyDungeon` (rooms, vaults,
  the lair). `JourneyLines`, `RoomLines` and `Say` hold the words.
- **A journey is its seed and the child's taps.** Every random draw comes from `Random(seed)`, and every tap is a `Command` (a `Reply` and its
  time). `Journey.replay(seed, hero, skills, world, commands)` rebuilds the same journey beat for beat. This is how the app saves after every
  tap and how a playtest note can be replayed. Nothing in the engine may use another source of randomness or time.
- **Days.** `Beat.effortSeconds()` estimates how long a beat takes a child. After `Journey.DAY_SECONDS` of it, the party camps (`Beat.Night`).
- **Nights are saved.** At each night the journey's state is copied into a `JourneyState` (`Journey.atNight()`), and the morning's dice are
  rolled fresh from the seed and the day. Resuming loads the last night (`Journey.fromNight`) and replays only that day's taps (decision #69).
- **Stories have a shape of their own (Story Engine v2).** The Storybook is a `Campaign` of `Book`s, each with chapters that open when the
  chapters they need are done, and a finale. A story (`Arc`) has a list of `Objective`s (get, reach, talk, gather, clear) and one `Climax`
  (`BossChoice`: fight or make peace; `PuzzleScene`: puzzles with nobody to fight; `Circuit`: a ring of stops and a choice at the end). Friends
  can travel with the hero (`Effect.Join`); places and roads can appear with a story (`shownWhen`); a story can be set in winter, have its
  way said instead of pointed (`Guide.DIRECTIONS`), or lose the baby dragon until the end. `StoryContractTest` plays every story every way it
  can end and holds it to the same promises.

What the journey is made from, in `rpg/*`:

| Package | What is in it |
|---|---|
| `content` | `Content`: the registry. Items, monsters, locations, roads, arcs, people, shops and flag-opened roads are `ContentPack`s built once, looked up by id. `CorePack` holds the shared world; every story has its own pack (`StoryPacks.kt`, `BookOnePacks.kt`, `BookTwoPacks.kt`) with its new people, places and items. A `Journey` takes a `Registry`, so tests can pass their own. |
| `world` | `Kingdom` (places and roads, `CoreKingdom`), `Terrain`, `RoomKind`, `WorldMemory` (what is remembered between adventures). |
| `story` | `Arc` (a story with variants, moments, setup, objectives and a climax), `Book`/`Campaign`/`CoreBooks` (the two books of the Storybook), `ArcPicker`, `Npc` and dialog graphs (`Dialog.kt`: conditions and effects), `Quest` (favors for the quest book, read from flags), `CoreArcs`, `CoreNpcs`, `CoreQuests`. |
| `hero` | `Hero` (class, stars, coins, bag, worn gear), `HeroClass`, `Power`, `Progression` (levels and unlocks). |
| `battle` | `Monster`, `Tier`, `CoreMonsters`; fights are rounds with a puzzle each. |
| `items` | `Item`, `Slot`, `Obstacle`, shops. |
| `learn` | `Skill`, `SkillBook` (levels), `ChallengeRecord`, `Challenge` kinds, `ChallengeFactory` (makes puzzles), `Coach` (hints and explanations), `Words` (numbers and letters said right), `SkillModule`s (directions, ordering, same and different, first/second/third, more and fewer, coins: each makes, explains and lists its own sentences), `Judging` (whether a try is right, for the screens). |
| `art` | `ArtManifest`: every character's layers, order, pivots and faces, and the `Stage` (where feet and choices go on a backdrop). The app builds its rigs from it, `scripts/art-review.py` stacks the same layers, and CI checks them. |
| `rpg/VoiceCatalog.kt` | Lists every sentence the game can say, for the build to record. |

### Content is data

A new person, monster, item, place, road, shop or story is an entry in a pack, plus a picture named after it (`art_npc_<id>_*`,
`art_monster_<id>_*`, `art_item_<id>`, `art_gear_<id>`, `art_scene_<place>`). `ArtCoverageTest` fails if content has no picture, and
`ContentRegistryTest` checks references (a road to a place that exists, an item a shop sells). See
[`docs/design/adding-content.md`](docs/design/adding-content.md). Puzzles themselves are code (`ChallengeFactory`), not data.

### Learning

Each skill has a level from 1 to 5 in `SkillBook`, moved by a windowed rule over recent first-try results (decision #54). The hero's own
level never makes puzzles harder. Obstacles are *costumes* (`Costume`): the terrain says what dresses the puzzle and the child's recent practice
picks the skill (`pickSkill`), so no skill takes over a journey. After the last miss a puzzle is explained out loud (`Coach.explain`). Every
answered puzzle is a `ChallengeRecord`, kept in `challenges.jsonl` for tuning and any later model.

### Words and voices

Every sentence the game says is plain text in code or content, with `<pet>`-style tags for who speaks, `{name}` for the dragon's name and
`[creak]` for a sound effect. `VoiceCatalog` lists all of them (by playing simulated adventures and by enumerating every small domain of
numbers, colors and names); the build records each one (`scripts/render-voice.py`, Kokoro through sherpa-onnx), and the phone plays the
recordings by fingerprint (`Voice.key`). A sentence that is not in the catalog is made on the phone by the same voice, slowly: so
`VoiceCatalogTest` fails when one is missing. Rules for writing lines are in decision #59.

## The app

```
MainActivity            hides the system bars, provides the narrator, sound, dragon name; title screen or adventure; Back asks first
ui/game/GameViewModel   holds the Journey; saves every tap; resumes a saved adventure; stores the hero when one ends
ui/game/TitleScreen     the camp: pick a hero, name the dragon, start or continue
ui/game/AdventureScreen draws a Beat: backdrop, cast, then the Tell/Ask/Choose/Travel/Shop/Found/Roll/Night beat on top
ui/game/Challenges.kt   the puzzle screens (AskBeat: counting, adding, colors, patterns, letters, tracing, memory, sorting, skip counting, jigsaw, and
                        screens for map and potion puzzles the journey doesn't deal yet); judge a try and reply Solved
ui/game/JourneyUi.kt    the map (TravelBeat), shops, people (NpcStand) and monsters (BattleStage) on stage
ui/game/QuestBookUi.kt  the quest book: story so far, open quests, next stop, and the bag (from `Journey.questBook()`)
ui/game/MagicFx.kt      magic effects the narrator's words set off (sparkles, poofs, the wizard's hat); Finale.kt: the end of an adventure
ui/art                  Rigs (layered characters), Pictures (art by name), Pictos (button symbols drawn in code)
audio                   Narrator (plays recordings, makes missing sentences), Sfx, VoiceBank, KokoroVoice
data/Save.kt            save.json, journey.json + journey.log + journey.night.json, challenges.jsonl; all in the app's private storage
feedback                FeedbackLog: the playtest note (screen, seed, taps, last things said)
```

The UI decides nothing about the story: it shows a beat and sends back a reply. Whether a try is right is decided by the engine's `Judging`.
In a tall window (a tablet on Android 16 may no longer be locked to landscape) the game is drawn in a 16:9 frame (`LandscapeFrame`).

### Saving

`save.json` has the hero, skill levels and what the world remembers, stored when an adventure ends. While one is under way, `journey.json`
(its seed and starting state) and `journey.log` (one line per tap) hold it; leaving, closing or losing the phone leaves it waiting at the camp
(decision #53). The save keeps its story, and each tap the signature of the beat it answered, so a newer build of the game
replays it as closely as it can (decision #68). `journey.night.json` is the state at the last night, so a resume replays one day at most
(decision #69). `challenges.jsonl` gets each puzzle as it is answered. Nothing leaves the phone: the app has no network permission, and no
cloud backup; moving to a new device brings the save along (decision #18, `res/xml/data_extraction_rules.xml`).

### Art

Art is drawn as code in `art/src/*.py` (SVG), built into layered WebP pictures by `art/build.py` (Chromium and ffmpeg), and committed as
`app/src/main/res/drawable-nodpi/art_*.webp`. `Rigs` stacks the layers of a character (body, gear, hat) and animates them; `Art.byName` finds a
picture by name in `ArtTable`, which the `artTable` Gradle task writes from the picture files at build time (no reflection). The layers of every character, their order and pivots are listed once in the engine's `ArtManifest`; `Rigs` is built from
it. Every layer is painted on its character's whole canvas and is mostly empty, so `ui/art/Layers` cuts each one down to
what is drawn when it is first loaded and keeps it in one shared cache (about 83% less memory than the whole pictures). The characters of
the next few beats (`Journey.upcoming`) are loaded in the background while the current one plays. Backdrops are 1920x1080 scenes. Known layering problems and the fix plan are in the review's section 6.

### Sound

Spoken words are the recordings above. Sound effects are small files in `assets/sfx` (CC0 packs and `scripts/make-sfx.py`; credits in
[`docs/SOUND_CREDITS.md`](docs/SOUND_CREDITS.md)). Held letter sounds and the dragon's growl are made, not spoken (decision #50). There is no music yet.

## Testing and CI

- `./gradlew :engine:test` runs about 80 tests: rules, content, learning rules, the command log, voice coverage, and the **balance
  harness** (`rpg/balance`): simulated children play many journeys and the tests hold what matters (levels follow ability, answers can't be
  guessed from where they sit, no forced fights, a sitting is about ten minutes, and one child playing thirty adventures reads both books).
  `./gradlew :engine:balanceReport` prints the full table. `StoryContractTest` holds every story to its promises.
- The `check` job runs the engine tests (all but the slow voice catalog), builds the release app, and checks the art layers against the
  manifest (`scripts/art-review.py --check`, which also fails a hat that comes down over the eyes), then draws every kind of beat at
  16:9 and 20:9 (`app/src/test/.../ScreenshotTest.kt`, Robolectric); the pictures are kept with the run as `screenshots`.
- The `Build` workflow: fetches the voice, lists and records every sentence, runs the engine tests, builds the debug APK, prints the balance
  report in the run summary, and on `main` publishes a new numbered release (`build-N`) with the APK (decision #65).
- Voice recordings: a pull request's run keeps its recordings as a `voice-cache` file, and the run on `main` after it merges brings
  them back, so main doesn't record them again.
- Playtest notes say how smoothly the game ran: frame times over the last ten seconds, every hitch of a tenth of a second or more, and
  memory in use.

## Dependencies

Kotlin 2.3, Android Gradle Plugin 9.3, Jetpack Compose (BOM 2025.09), activity-compose, lifecycle. On the phone: sherpa-onnx (Apache-2.0) and
the Kokoro v0.19 voice model (Apache-2.0), which includes espeak-ng data (GPL-3.0; see area X3 of the plan). minSdk 26, targetSdk 36.

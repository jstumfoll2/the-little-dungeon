package com.littledungeon.engine.rpg.content

import com.littledungeon.engine.model.Who
import com.littledungeon.engine.rpg.battle.Drop
import com.littledungeon.engine.rpg.battle.Monster
import com.littledungeon.engine.rpg.battle.Tier
import com.littledungeon.engine.rpg.items.BattleUse
import com.littledungeon.engine.rpg.items.Item
import com.littledungeon.engine.rpg.items.ItemKind
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.run.Actor
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.Climax
import com.littledungeon.engine.rpg.story.Cloud
import com.littledungeon.engine.rpg.story.Clue
import com.littledungeon.engine.rpg.story.Cond
import com.littledungeon.engine.rpg.story.DialogNode
import com.littledungeon.engine.rpg.story.Effect
import com.littledungeon.engine.rpg.story.Guest
import com.littledungeon.engine.rpg.story.Guide
import com.littledungeon.engine.rpg.story.Light
import com.littledungeon.engine.rpg.story.Moment
import com.littledungeon.engine.rpg.story.Npc
import com.littledungeon.engine.rpg.story.Objective
import com.littledungeon.engine.rpg.story.Opening
import com.littledungeon.engine.rpg.story.OpeningOption
import com.littledungeon.engine.rpg.story.Option
import com.littledungeon.engine.rpg.story.PeaceStep
import com.littledungeon.engine.rpg.story.ShopDef
import com.littledungeon.engine.rpg.story.Start
import com.littledungeon.engine.rpg.story.Variant
import com.littledungeon.engine.rpg.world.Location
import com.littledungeon.engine.rpg.world.LocationKind
import com.littledungeon.engine.rpg.world.Road
import com.littledungeon.engine.rpg.world.Terrain

internal fun o(said: String, icon: String, next: String? = null, effects: List<Effect> = emptyList(), needs: List<Cond> = emptyList()) =
    Option(said, icon, next, effects, needs)

internal fun n(id: String, says: String, options: List<Option> = emptyList(), effects: List<Effect> = emptyList()) =
    DialogNode(id, says, options, effects)

internal fun bye(said: String = "Say goodbye") = o(said, "talk_leave")

/** Castle Whisperwood is on the map once Ruby's Quest has begun, and stays there. */
internal val castleShown: Cond = Cond.AnyOf(Cond.ArcIs("rubys_quest"), Cond.ArcIs("ink_shadow"), Cond.StoryDone("rubys_quest"))

/**
 * Book One, chapter 5: Ruby's Quest. Everyone says the dragon carried Princess Ruby off, but Ruby climbed out of her own
 * tower to chase whatever is eating the castle's stories. Castle Whisperwood comes onto the map, north of camp, with the
 * Undercroft below it. Ruby joins the hero in the Undercroft, and at the bottom the two of them put the castle's torn
 * tapestry back together, which shows the Ink Shadow for the first time. Nobody to fight; the way is said, not pointed.
 */
object RubyPack : ContentPack {
    override val id = "rubys_quest"

    override val locations = listOf(
        Location(
            "castle_whisperwood", "Castle Whisperwood", LocationKind.TOWN, 0.27f, 0.12f,
            "A white castle with pointy blue towers, and flags that flap in the wind.",
            residents = listOf("ruby", "nurse_maud", "guard_tam", "sir_dash"), shops = listOf("castle_kitchen"), shownWhen = castleShown,
        ),
        Location(
            "undercroft", "The Undercroft", LocationKind.DUNGEON, 0.20f, 0.07f,
            "Deep under the castle, old stone stairs wind down into the dark.",
            guardian = "ink_blot", puzzles = listOf(Skill.ADDITION, Skill.ORDERING, Skill.DIRECTIONS), shownWhen = castleShown,
        ),
        Location(
            "lair_tapestry", "The Tapestry Hall", LocationKind.LAIR, 0.38f, 0.08f,
            "A long, quiet hall at the very bottom of the castle, where a great tapestry hangs in the dark.",
            theme = "tapestry_hall", shownWhen = Cond.AnyOf(Cond.ArcIs("rubys_quest"), Cond.StoryDone("rubys_quest")),
        ),
    )

    override val roads = listOf(
        Road("hermit_hill", "castle_whisperwood", Terrain.ROAD, 0),
        Road("castle_whisperwood", "undercroft", Terrain.ROAD, 0),
        Road("undercroft", "lair_tapestry", Terrain.ROAD, 1),
        // The old mine tunnels come up under the castle.
        Road("gloomwood_mine", "lair_tapestry", Terrain.MOUNTAIN, 2),
    )

    override val items = listOf(
        Item("tapestry_thread", "Tapestry Thread", ItemKind.QUEST, "A golden thread from the castle's tapestry. Ruby gave it to you to remember."),
        Item("castle_key", "Castle Key", ItemKind.QUEST, "A big old key to the castle's cellars."),
    )

    override val monsters = listOf(
        Monster(
            "ink_blot", "Inky Blot", Tier.MINI_BOSS, 34, 6, listOf(Skill.PATTERNS, Skill.COUNTING, Skill.COLORS), Who.SHADOW,
            "A blot of ink slides off the wall and puffs itself up. <shadow>Shoo! The big shadow said nobody comes down here.",
            "The blot shrinks to a tiny dot and rolls away into a crack. <shadow>Wait for me, big shadow!",
            "The blot splashes ink in your eyes, and you stumble back up the stairs.",
            coins = 10..16, drops = listOf(Drop("castle_key", 100)), roams = false,
        ),
    )

    override val shops = listOf(ShopDef("castle_kitchen", "The Castle Kitchen", "nurse_maud", listOf("honey_cake", "berry", "big_potion", "friendship_cookie")))

    private val ruby = Npc(
        "ruby", "Princess Ruby", "Princess of Whisperwood", Who.RUBY,
        "Ruby is the princess of Castle Whisperwood. She is brave and curious, and she reads every story in the castle. When the castle's stories began to vanish, she climbed out of her tower on a rope of bedsheets to find out why.",
        "Hello! I am Ruby. Nobody carried me off. I went to find out who is eating our stories.",
        listOf(Start("along", Cond.Flag("run:ruby_along")), Start("hub")),
        listOf(
            n(
                "hub", "Shall we go on an adventure together? I am good at putting things in order.",
                listOf(
                    o("Ask Ruby to come along", "talk_help", "join", listOf(Effect.Join("ruby"), Effect.SetFlag("run:ruby_along"), Effect.Relation("ruby", 1))),
                    o("Ask about the tapestry", "talk_ask", "tapestry"),
                    bye(),
                ),
            ),
            n("join", "Hooray! I will fetch my cloak. If a puzzle has pictures to put in order, ask me.", listOf(bye("Let's go!"))),
            n("tapestry", "The tapestry tells the whole story of the castle again, from the very first stone. We did that together!", listOf(o("We did!", "talk_yes", "hub"))),
            n("along", "I am right here beside you. Where shall we go next?", listOf(bye("Off we go"))),
        ),
        actor = Actor.RUBY,
        helpsWith = Skill.ORDERING,
        helpLine = "I love putting things in order! That one does not go there. Let me cross it out.",
        spareLine = "Let me do these ones! I put every story in the castle in order, you know. First this one, then this one, then this one. There!",
        presentWhen = Cond.StoryDone("rubys_quest"),
    )

    private val maud = Npc(
        "nurse_maud", "Nurse Maud", "Ruby's nurse", Who.GRANNY,
        "Maud has looked after Ruby since she was a baby, and now she runs the castle kitchen. She is worried sick, but she knows Ruby better than anybody.",
        "Oh, a visitor! Have you come about our Ruby? Come in, come in, the kettle is on.",
        listOf(Start("home", Cond.StoryDone("rubys_quest")), Start("hub")),
        listOf(
            n(
                "hub", "Everybody says the dragon took her. I am not so sure.",
                listOf(
                    o("Ask about Ruby", "talk_ask", "ruby"),
                    o("Buy something to eat", "talk_buy", "shop"),
                    bye(),
                ),
            ),
            n(
                "ruby", "Ruby always wanted an adventure. Last night she told me the castle's stories were going missing, and that she would find out why. And this morning, my bedsheets were gone too!",
                listOf(o("She went on her own", "talk_think", "hub")), listOf(Effect.SetFlag("knows_ruby_left")),
            ),
            n("shop", "Here you are. Something warm for the road.", emptyList(), listOf(Effect.Shop("castle_kitchen"))),
            n(
                "home", "Ruby is home, and she tells me every story twice now! Will you have something to eat?",
                listOf(o("Buy something to eat", "talk_buy", "shop"), bye()),
            ),
        ),
        shop = "castle_kitchen",
    )

    private val tam = Npc(
        "guard_tam", "Guard Tam", "Castle guard", Who.GUARD,
        "Tam guards the castle gate, all day and all night. Tam saw something very strange last night, and nobody has asked about it.",
        "Halt! Oh, it is only you. Good day.",
        listOf(Start("hub")),
        listOf(
            n(
                "hub", "I am on guard. Nothing gets past me. Well, almost nothing.",
                listOf(o("Ask what Tam saw", "talk_ask", "saw"), bye()),
            ),
            n(
                "saw", "Last night I saw a girl climbing down the tower on a rope of bedsheets! She ran straight down the cellar stairs, and she had a lantern. No dragon at all.",
                listOf(o("Thank you, Tam", "talk_yes", "hub")), listOf(Effect.SetFlag("knows_ruby_left"), Effect.Relation("guard_tam", 1)),
            ),
        ),
    )

    private val dash = Npc(
        "sir_dash", "Sir Dash", "The fastest knight", Who.TOWNSMAN,
        "Sir Dash is the fastest knight in Whisperwood, and the quickest to make up his mind. He was sure the dragon took the princess, before he had even looked.",
        "Sir Dash, at your service! The fastest knight in the kingdom.",
        listOf(Start("sorry", Cond.StoryDone("rubys_quest")), Start("believed", Cond.Flag("run:believed_dash")), Start("hub")),
        listOf(
            n(
                "believed", "You believed me! Thank you. Not everybody does. Have you found that dragon yet?",
                listOf(
                    o("Tell him Ruby left", "talk_think", "think", needs = listOf(Cond.Flag("knows_ruby_left"))),
                    o("Say goodbye", "talk_leave"),
                ),
            ),
            n(
                "hub", "The dragon took the princess, I am sure of it! Who else could it be?",
                listOf(
                    o("Tell him Ruby left", "talk_think", "think", needs = listOf(Cond.Flag("knows_ruby_left"))),
                    o("Say goodbye", "talk_leave"),
                ),
            ),
            n("think", "She climbed out by herself? Oh dear. I galloped off before I looked. Next time, I will look first, and gallop second.", listOf(bye())),
            n("sorry", "I went up the mountain and said sorry to the dragon. It was very kind about it. It even gave me a ride!", listOf(bye("Wave goodbye"))),
        ),
    )

    override val npcs = listOf(ruby, maud, tam, dash)

    /** The torn tapestry's pictures, in the order the castle's story happened. */
    private val tapestry = listOf("tapestry_castle", "tapestry_dragon", "tapestry_crown")

    val arc = Arc(
        id = "rubys_quest",
        title = "Ruby's Quest",
        summary = "Everybody says the dragon carried off Princess Ruby. But the baby dragon says dragons do not do that, so we went to Castle Whisperwood to find out.",
        clues = listOf(
            Clue("knows_ruby_left", "We found out that Ruby was not taken at all. She climbed out of her tower on a rope of bedsheets, and ran down to the cellars."),
        ),
        lairId = "lair_tapestry",
        objectives = listOf(Objective.Reach("castle_whisperwood"), Objective.Clear("undercroft"), Objective.Reach("lair_tapestry")),
        guide = Guide.DIRECTIONS,
        opening = Opening(
            "Did the dragon really carry off Princess Ruby?",
            listOf(
                OpeningOption(
                    "talk_yes", "Believe Sir Dash",
                    "<townsman>Ha! I knew you would believe me. <pet>Hmm. Sir Dash is very fast, but I do not think he looked first. Let's go and see for ourselves.",
                    flag = "run:believed_dash",
                ),
                OpeningOption("talk_think", "Go and find out", "<pet>Good thinking! Let's go and find out what really happened."),
            ),
        ),
        setup = listOf(
            "A knight gallops into camp on a tall white horse. <townsman>Help! Princess Ruby is gone! The dragon must have carried her off!",
            "<pet>That is not true! Dragons do not carry off princesses. Not ever!",
            "<elder>Castle Whisperwood is up in the north, little adventurer, and you have never been there before. Nobody can point the way this time, so listen carefully to which way to go.",
            "<pet>Let's go and find out what really happened.",
        ),
        returnSetup = listOf(
            "Sir Dash gallops into camp again. <townsman>The princess is gone again, and this time I am sure it was the dragon!",
            "<pet>Here we go again. Let's go to the castle and find out what really happened.",
        ),
        sealed = "A heavy iron gate blocks the way to the bottom of the castle. <pet>We have to go through the Undercroft first.",
        gateOpens = "The last door of the Undercroft creaks open, and a long stair leads all the way down to the bottom of the castle.",
        moments = listOf(
            Moment("hermit_hill", "Hazel lets you look through her long brass telescope. Far to the north, a rope of bedsheets hangs from the tallest tower of a white castle. <pet>Somebody climbed out of that window!"),
            Moment("mossbrook", "The castle bells rang all night, says Mayor Tilly, and everyone is talking about the princess. <pet>I bet the dragon was fast asleep."),
            Moment(
                "castle_whisperwood",
                "Castle Whisperwood! Up close, the tallest tower has a long rope of knotted bedsheets hanging from its window, right down to the grass. <pet>Look! Nobody carried Ruby off. She climbed down!",
                effects = listOf(Effect.SetFlag("knows_ruby_left")),
            ),
            Moment(
                "undercroft",
                "At the bottom of the first stair, a lantern glows. A girl with a red cape and a little crown jumps out. <ruby>Shh! I am Ruby. Something is eating the castle's stories, and I followed its inky footprints all the way down here. Will you come with me? <pet>Yes! Let's go together.",
                effects = listOf(Effect.Join("ruby"), Effect.SetFlag("run:ruby_along")),
            ),
            Moment(
                "gloomwood_mine", "A cold wind blows up from the deepest tunnel, the one that goes toward the castle. <pet>Brr. Something is down there.",
            ),
        ),
        variants = listOf(
            Variant(
                "torn_tapestry",
                "At the very bottom of the castle hangs a great tapestry, as tall as a house. But it is torn and blank, with only a few pictures left. <ruby>This tapestry told the whole story of the castle. Now look at it! Will you help me put the pictures back, in the right order?",
                fightEnd = "",
                peaceEnd = "The last picture goes back, and the tapestry glows from top to bottom. Then, in the very last picture, something moves: a dark shape slips out of the tapestry and away down a crack in the floor. <ruby>That is it! That is what has been eating our stories! <pet>It looked so sad. Ruby, the dragon did not take you after all.",
                afterword = "Ruby ties a golden thread from the tapestry around your wrist, so you will remember. Up at camp, Sir Dash goes off to say sorry to the dragon. <pet>And somewhere deep under the castle, something is crying.",
            ),
            Variant(
                "inky_footprints",
                "Inky footprints lead all the way to a great tapestry at the bottom of the castle. Half its pictures have been nibbled away, and only blank cloth is left. <ruby>The footprints stop here. If we put the pictures back in the right order, maybe the tapestry will show us who did it.",
                fightEnd = "",
                peaceEnd = "The pictures go back one by one, and the tapestry shines like new. In its last picture there is a shadow that was not there before. It blinks two big sad eyes, and slips away down a crack. <ruby>A shadow that eats stories! <pet>It did not look scary. It looked lonely.",
                afterword = "Ruby gives you a golden thread from the tapestry, to remember. And Sir Dash rides up the mountain with a basket of cookies for the dragon, to say sorry. <pet>I knew dragons do not carry off princesses.",
            ),
        ),
        climax = Climax.PuzzleScene(
            listOf(
                PeaceStep(
                    Skill.ORDERING, "<ruby>The tapestry tells the castle's story, from the very beginning. But its pictures are all gone.",
                    "<ruby>Yes! First, the castle was built.", pictures = tapestry, shown = 0,
                ),
                PeaceStep(
                    Skill.ORDERING, "<ruby>After the castle was built, a visitor came flying over the towers.",
                    "<ruby>The great red dragon! It came to say hello. It never carried anybody off.", pictures = tapestry, shown = 1,
                ),
                PeaceStep(
                    Skill.ORDERING, "<ruby>And the last picture is of the day I became the princess.",
                    "<ruby>My crown! The tapestry is whole again. Look, it is glowing!", pictures = tapestry, shown = 2,
                ),
            ),
        ),
    )

    override val arcs = listOf(arc)
}

/**
 * Book One's finale: the Ink Shadow and the Storybook Ball. The Shadow is a page nobody ever wrote a story for, and it has
 * been eating sad stories because it has none of its own. Friends from the whole book each give a remembered picture; the
 * Inkdeep under the castle replays the book's puzzles; at its heart the child either listens and puts the Shadow's own story
 * in order, or shines the friends' pictures at it. Either way, the Storybook Ball follows.
 */
object InkShadowPack : ContentPack {
    override val id = "ink_shadow"

    private val shown = Cond.ArcIs("ink_shadow")

    override val locations = listOf(
        Location(
            "inkdeep", "The Inkdeep", LocationKind.DUNGEON, 0.31f, 0.24f,
            "A crack has opened in the hill below the castle, and pages float down inside it like falling leaves.",
            guardian = "scribble_beast", puzzles = listOf(Skill.LETTERS, Skill.COUNTING, Skill.PATTERNS), shownWhen = shown,
        ),
        Location(
            "lair_inkdeep", "The Heart of the Inkdeep", LocationKind.LAIR, 0.36f, 0.32f,
            "A great dark hall of floating pages, deep under everything.",
            theme = "inkdeep", shownWhen = shown,
        ),
    )

    override val roads = listOf(
        Road("castle_whisperwood", "inkdeep", Terrain.ROAD, 1),
        Road("inkdeep", "lair_inkdeep", Terrain.ROAD, 1),
        Road("spider_caves", "lair_inkdeep", Terrain.SWAMP, 2),
    )

    override val items = listOf(
        Item("shadow_page", "Shadow Page", ItemKind.QUEST, "A small dark page that curls up in your hand like a sleepy cat."),
        Item("ball_cake", "Storybook Ball Cake", ItemKind.CONSUMABLE, "A slice of cake from the Storybook Ball, with a sugar book on top. It heals a lot.", price = 9, use = BattleUse.HEAL, power = 18),
    )

    override val monsters = listOf(
        Monster(
            "scribble_beast", "Scribble Beast", Tier.MINI_BOSS, 42, 7, listOf(Skill.LETTERS, Skill.PATTERNS, Skill.COUNTING), Who.SHADOW,
            "A tangle of scribbles rears up out of the pages. <shadow>Scribble, scrabble! These pages are for the big shadow!",
            "The scribbles come undone and float away like smoke. <shadow>Oh. I was only a doodle anyway.",
            "The Scribble Beast scribbles all over you, and you wake up somewhere safe.",
            coins = 14..20, drops = listOf(Drop("ball_cake", 40)), roams = false,
        ),
    )

    /** One remembered picture from each friend of the book: from the friend, or from someone in their town who knew them. */
    private fun picture(at: String, flag: String, friend: Cond, fromFriend: String, fromTown: String) = listOf(
        Moment(at, fromFriend, needs = listOf(friend), effects = listOf(Effect.SetFlag(flag))),
        Moment(at, fromTown, needs = listOf(Cond.Not(friend)), effects = listOf(Effect.SetFlag(flag))),
    )

    private val pictures = listOf(
        Objective.Part("run:picture_please", "mossbrook"),
        Objective.Part("run:picture_scale", "pennywhistle"),
        Objective.Part("run:picture_lantern", "lantern_hollow"),
        Objective.Part("run:picture_shell", "fishers_dock"),
        Objective.Part("run:picture_thread", "castle_whisperwood"),
    )

    /** The Ink Shadow's own story, in picture cards: a blank page, lonely, eating the pages, then meeting the hero. */
    private val shadowStory = listOf("story_blank", "story_lonely", "story_eating", "story_friend")

    val arc = Arc(
        id = "ink_shadow",
        title = "The Ink Shadow and the Storybook Ball",
        summary = "The Storybook is nearly blank. The Ink Shadow lives in a crack under Castle Whisperwood, and our friends' pictures can help us face it.",
        clues = listOf(Clue("run:picture_please", "The Baron's page that says Please was the Ink Shadow's very first message.")),
        lairId = "lair_inkdeep",
        objectives = listOf(Objective.Gather(pictures, n = 3), Objective.Clear("inkdeep"), Objective.Reach("lair_inkdeep")),
        setup = listOf(
            "The Great Storybook is nearly blank. Its pages are gray, and the baby dragon hides in your cloak.",
            "<elder>Little adventurer, this is the last chapter of the book. The Ink Shadow has been eating sad stories, and now it lives in a crack under Castle Whisperwood.",
            "<elder>Every friend you made in this book remembers a picture from their story. Bring three of those pictures, and they will shine like lanterns in the dark.",
            "<pet>I am a little bit scared. But I will be brave, if you are.",
        ),
        returnSetup = listOf(
            "The Storybook's pages are going gray again! <elder>The Ink Shadow is hungry once more. Gather your friends' pictures, little adventurer.",
        ),
        sealed = "The dark hall is too dark to cross. <pet>We need more of our friends' pictures to light the way, and we have to get through the Inkdeep.",
        gateOpens = "You hold up your friends' pictures, and they shine like lanterns. The dark hall lights up, page by floating page.",
        afterwordAt = "storybook_ball",
        // Rivals count, gently: every boss of the book who was beaten instead of befriended leaves one Shadow cloud to clear.
        clouds = listOf(
            Cloud(
                Cond.Flag("rival:baron_grumblewick"),
                PeaceStep(
                    Skill.LETTERS,
                    "A dark cloud blocks the hall, made of the Baron's sad ink. <pet>A Shadow cloud! The Baron never got to be our friend, so the Shadow kept his sadness. Find the letter to blow it away.",
                    "Whoosh! The Baron's cloud blows away. <pet>One day we will make friends with him.",
                ),
            ),
            Cloud(
                Cond.Flag("rival:big_dragon"),
                PeaceStep(
                    Skill.COUNTING,
                    "A smoky cloud rolls in, gray like the big dragon's sad smoke. <pet>Another Shadow cloud. We fought the dragon, and it went home sad. Count the gems hidden in the smoke to blow it away.",
                    "Whoosh! The smoky cloud is gone. <pet>I hope the big dragon is happy now.",
                ),
            ),
            Cloud(
                Cond.Flag("rival:bat_king"),
                PeaceStep(
                    Skill.PATTERNS,
                    "A cloud of flapping dark shapes swirls around you, like scared little bats. <pet>The Bat King's cloud! The bats were scared, and we chased them. Find what comes next to blow it away.",
                    "Whoosh! The flapping cloud flies off. <pet>Bats are not scary. They are just little.",
                ),
            ),
            Cloud(
                Cond.Flag("rival:beaver_queen"),
                PeaceStep(
                    Skill.NUMBERS,
                    "A wet gray cloud drips all over the floor, plip, plop, like the Beaver Queen's broken dam. <pet>Her cloud! We broke her dam instead of helping. Find the number to blow it away.",
                    "Whoosh! The dripping cloud is gone. <pet>Next time, let's help her build a door.",
                ),
            ),
        ),
        // The Storybook Ball: every friend made in the book comes. Someone who was beaten instead stays at home.
        guests = listOf(
            Guest("professor_hoot"),
            Guest("ruby", Cond.StoryDone("rubys_quest")),
            Guest("baron_grumblewick", Cond.Flag("friend:baron_grumblewick")),
            Guest("wren_girl", Cond.StoryDone("dragon_peak")),
            Guest("big_dragon", Cond.Flag("friend:big_dragon")),
            Guest("pip_bat", Cond.StoryDone("thousand_lanterns")),
            Guest("bat_king", Cond.Flag("friend:bat_king")),
            Guest("kit_beaver", Cond.StoryDone("quiet_river")),
            Guest("beaver_queen", Cond.Flag("friend:beaver_queen")),
            // The Ink Shadow itself, once it has a story of its own.
            Guest("ink_shadow", Cond.Flag("friend:ink_shadow"), art = "npc_page_sprite"),
        ),
        missingGuests = "A few seats at the long table stay empty: the ones for friends you never got to make. <pet>Maybe next time they will come too.",
        // Every friend's home lights up on the map: they are all helping.
        lights = listOf(
            Light("mossbrook", Cond.StoryDone("missing_pages")),
            Light("pennywhistle", Cond.StoryDone("dragon_peak")),
            Light("lair_peak", Cond.Flag("friend:big_dragon")),
            Light("lantern_hollow", Cond.StoryDone("thousand_lanterns")),
            Light("fishers_dock", Cond.StoryDone("quiet_river")),
            Light("castle_whisperwood", Cond.StoryDone("rubys_quest")),
        ),
        moments = picture(
            "mossbrook", "run:picture_please", Cond.Flag("friend:baron_grumblewick"),
            "Baron Grumblewick is reading stories to the children of Mossbrook. He gives you a page with one word on it. <baron>Please. The blank page that said Please. Take it. It was asking for a friend.",
            "In the Mossbrook library, Mayor Tilly finds an old page with one word on it: Please. <pet>That is the page the wind blew to us, a long time ago!",
        ) + picture(
            "pennywhistle", "run:picture_scale", Cond.Flag("friend:big_dragon"),
            "Wren runs up with a shiny red scale. <child>The dragon gave me this! It says to tell you it is not scared of shadows. Take it with you.",
            "Wren gives you a picture she drew of a big warm dragon, curled up in the snow. <child>For luck. Dragons are not scared of anything.",
        ) + picture(
            "lantern_hollow", "run:picture_lantern", Cond.Flag("friend:bat_king"),
            "Pip flutters down with a tiny lantern. <critter>Take my lantern! I am not scared of the dark anymore, so you need it more than me.",
            "Lumi gives you a picture of a thousand lanterns, all glowing. <pet>It shines even in the dark!",
        ) + picture(
            "fishers_dock", "run:picture_shell", Cond.Flag("friend:beaver_queen"),
            "Kit swims up and drops a pink shell in your hand. <child>Mama says this shell sings. Maybe it can sing to the shadow.",
            "Finn gives you a shell that hums like the river. <pet>Listen! It is singing.",
        ) + picture(
            "castle_whisperwood", "run:picture_thread", Cond.StoryDone("rubys_quest"),
            "Ruby runs down the castle steps. <ruby>Here, a thread from the tapestry. The shadow was in its last picture, remember? This will help it find its way.",
            "Nurse Maud gives you a golden thread from the castle tapestry. <granny>Ruby said you would need this. Off you go, and be careful!",
        ) + listOf(
            Moment("castle_whisperwood", "Below the castle, a long dark crack has opened in the hill, and pages float down into it like falling leaves. <pet>That crack goes all the way down to the Inkdeep."),
        ),
        variants = listOf(
            Variant(
                "blank_page",
                "In the middle of the hall, the Ink Shadow towers over you, made of every sad story it has eaten. It has two big sad eyes. <shadow>Go away! These stories are mine now. I never had one of my own. Nobody ever wrote one for me.",
                fightEnd = "You hold up your friends' pictures, and they shine so brightly that the Ink Shadow shrinks, and shrinks, until it is just one small dark page. It curls up in your hand. All the stolen stories fly home to the Storybook, flap, flap, flap. <pet>It is so small now. Can we keep it safe?",
                peaceEnd = "The last picture goes in, and the Ink Shadow stops being a shadow. It is a page with a story on it now: its own story, with you in it. It turns into a little paper sprite and does a happy twirl. <shadow>I have a story! A real one! <narrator>All the stolen pages fly home to the Storybook, flap, flap, flap. <pet>You made a friend out of a shadow!",
                afterword = "That night there is a Ball at Castle Whisperwood. Every friend you made comes, in their very best clothes. There is music, and dancing, and a cake shaped like a book. Professor Hoot reads the whole Storybook aloud, from the first page to the last. <pet>This is the best night ever!",
            ),
            Variant(
                "hungry_shadow",
                "The pages swirl around the hall like snowflakes, and in the middle the Ink Shadow is eating them, one after another, gulp, gulp. It looks up with two big sad eyes. <shadow>Every sad story makes me bigger. But I am still empty inside. Why am I still empty?",
                fightEnd = "Your friends' pictures shine out, one, two, three, and the Ink Shadow shrinks back into a single small page. It stops eating, and the stolen stories fly home to the Storybook, flap, flap, flap. <pet>Look, it is just a little page now. It looks sleepy.",
                peaceEnd = "Once its own story is in order, the Ink Shadow is not empty anymore. It glows, and folds itself into a little paper sprite with a smile. <shadow>I am full! Full of my very own story. <narrator>The stolen pages fly home to the Storybook, flap, flap, flap. <pet>Nobody is lonely now. Not even the shadow.",
                afterword = "And so there is a Ball at Castle Whisperwood, with lanterns, music and a cake shaped like a book. All your friends dance together, and Professor Hoot reads the whole Storybook aloud, right to the very end. <pet>The Storybook is whole again!",
            ),
        ),
        climax = Climax.BossChoice(
            bossId = "ink_shadow",
            ask = "What will you do about the Ink Shadow?",
            fightLabel = "Shine your friends' pictures",
            peaceLabel = "Listen to the Ink Shadow",
            friendArt = "npc_page_sprite",
            peaceSteps = listOf(
                PeaceStep(
                    Skill.ORDERING, "<shadow>Nobody ever told my story. Here is how it begins: first, I was a blank page, with nothing on me at all.",
                    "<shadow>Then I was lonely. All on my own, with no story.", pictures = shadowStory, shown = 1,
                ),
                PeaceStep(
                    Skill.ORDERING, "<shadow>I was so lonely, and so hungry for a story of my own.",
                    "<shadow>I ate the Storybook's pages. I am sorry. I only wanted a story.", pictures = shadowStory, shown = 2,
                ),
                PeaceStep(
                    Skill.ORDERING, "<shadow>And the last part of my story is you.",
                    "<shadow>And then I met you, and we were friends. That is the happy ending!", pictures = shadowStory, shown = 3,
                ),
            ),
        ),
    )

    override val arcs = listOf(arc)
}

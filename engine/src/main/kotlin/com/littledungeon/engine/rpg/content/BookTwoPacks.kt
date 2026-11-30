package com.littledungeon.engine.rpg.content

import com.littledungeon.engine.model.Who
import com.littledungeon.engine.rpg.battle.Drop
import com.littledungeon.engine.rpg.battle.Monster
import com.littledungeon.engine.rpg.battle.Tier
import com.littledungeon.engine.rpg.items.BattleUse
import com.littledungeon.engine.rpg.items.Item
import com.littledungeon.engine.rpg.items.ItemKind
import com.littledungeon.engine.rpg.items.Slot
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.run.Actor
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.Climax
import com.littledungeon.engine.rpg.story.Clue
import com.littledungeon.engine.rpg.story.Cond
import com.littledungeon.engine.rpg.story.Effect
import com.littledungeon.engine.rpg.story.Guide
import com.littledungeon.engine.rpg.story.Moment
import com.littledungeon.engine.rpg.story.Npc
import com.littledungeon.engine.rpg.story.Objective
import com.littledungeon.engine.rpg.story.PeaceStep
import com.littledungeon.engine.rpg.story.ShopDef
import com.littledungeon.engine.rpg.story.Start
import com.littledungeon.engine.rpg.story.Variant
import com.littledungeon.engine.rpg.world.Location
import com.littledungeon.engine.rpg.world.LocationKind
import com.littledungeon.engine.rpg.world.Road
import com.littledungeon.engine.rpg.world.Terrain

// Book Two, "The Hero's Own Story": the Storybook is whole, and the hero's own adventures write the pages of a new book.

/** The Goblin Den is on the map from the Goblin King's story on. */
internal val denShown: Cond = Cond.AnyOf(Cond.ArcIs("goblin_king"), Cond.ArcIs("lost_baby_dragon"), Cond.StoryDone("goblin_king"))

/** One story's own places and roads are on the map only while it is told. */
private fun only(arcId: String): Cond = Cond.ArcIs(arcId)

/** A Book Two friend is at home once their story ended as friends, except while their own story is told again. */
private fun befriended(bossId: String, arcId: String): Cond =
    Cond.Not(Cond.AnyOf(Cond.Not(Cond.Flag("friend:$bossId")), Cond.ArcIs(arcId)))

/**
 * The Goblin King Who Couldn't Read. Grubnik has been taking Whisperwood's signs because he is ashamed he can't read them.
 * Each sign is a picture and a first letter, so the child matches a sound to a picture and nobody reads a word. The Goblin
 * Den is in the western hills, so not every lair is in the east.
 */
object GoblinPack : ContentPack {
    override val id = "goblin_king"

    override val locations = listOf(
        Location(
            "goblin_den", "The Goblin Den", LocationKind.DUNGEON, 0.09f, 0.31f,
            "A cave in the western hills, stuffed full of road signs.",
            guardian = "sign_troll", puzzles = listOf(Skill.LETTERS, Skill.SAME_DIFFERENT, Skill.LETTERS), shownWhen = denShown,
        ),
        Location(
            "lair_goblin_throne", "Grubnik's Throne", LocationKind.LAIR, 0.05f, 0.10f,
            "A wobbly throne made of road signs, high in the western hills.",
            theme = "goblin_throne", shownWhen = only("goblin_king"),
        ),
    )

    override val roads = listOf(
        Road("meadow", "goblin_den", Terrain.FOREST, 1),
        Road("goblin_den", "lair_goblin_throne", Terrain.MOUNTAIN, 2),
        // A goblin tunnel comes up in the castle cellars.
        Road("undercroft", "lair_goblin_throne", Terrain.ROAD, 1),
    )

    override val items = listOf(
        Item("letter_sign", "Letter Sign", ItemKind.QUEST, "A road sign with a picture and one big letter on it."),
        Item("paper_crown", "Paper Crown", ItemKind.EQUIPMENT, "A crown folded from an old sign. The goblins bow when you wear it.", price = 6, slot = Slot.HEAD, hp = 2, funny = true),
    )

    override val monsters = listOf(
        Monster(
            "sign_troll", "Sign Troll", Tier.MINI_BOSS, 38, 6, listOf(Skill.LETTERS, Skill.COUNTING, Skill.NUMBERS), Who.GROWLER,
            "A troll sits on a pile of signs. <growler>King Grubnik said guard the signs. So I guard them. What do they say? Do not ask me.",
            "The troll slides off the pile of signs. <growler>Fine, take one. They all look the same to me anyway.",
            "The troll waves a big sign at you, and the wind blows you out of the cave.",
            coins = 12..18, drops = listOf(Drop("letter_sign", 100)), roams = false,
        ),
        Monster(
            "grubnik", "King Grubnik", Tier.BOSS, 58, 8, listOf(Skill.LETTERS, Skill.COUNTING, Skill.PATTERNS, Skill.COLORS), Who.GOBLIN,
            "King Grubnik jumps up on his throne of signs. <goblin>Mine! All the signs are mine! Nobody gets to look at them!",
            "Grubnik's crown of signs falls off. <goblin>All right, all right. Take your silly signs back.",
            "Grubnik throws a whole pile of signs, and you are buried until bedtime.",
            coins = 20..30, drops = listOf(Drop("paper_crown", 60)), roams = false,
        ),
    )

    private val snig = Npc(
        "snig", "Snig", "Grubnik's nephew", Who.GOBLIN,
        "Snig is a little goblin who loves jokes and apples. His uncle is King Grubnik. Snig knows a secret about his uncle, and he worries about him.",
        "Psst! Hello! I am Snig. Do not tell my uncle I came all the way to your camp.",
        listOf(Start("hub")),
        listOf(
            n(
                "hub", "My uncle took all the signs. But he is not bad. Do you want to know why?",
                listOf(
                    o("Ask why", "talk_ask", "why", listOf(Effect.SetFlag("knows_grubnik_ashamed"))),
                    o("Ask Snig to come along", "talk_help", "join", listOf(Effect.Join("snig"), Effect.Relation("snig", 1))),
                    bye(),
                ),
            ),
            n("why", "Uncle Grubnik cannot read the signs, and everybody laughs at him. So he took them all, so nobody can read them. Shh! He is ashamed.", listOf(o("Poor Grubnik", "talk_yes", "hub"))),
            n("join", "Really? I know the way to the Den! And I know my letters a little bit.", listOf(bye("Let's go!"))),
        ),
        actor = Actor.GOBLIN,
        helpsWith = Skill.LETTERS,
        helpLine = "I know that letter sound! It is not that one. Let me cross it out.",
        presentWhen = only("goblin_king"),
    )

    /** King Grubnik, once he can read: he lives in Mossbrook now, reading every sign out loud, and helps with letters. */
    private val grubnikFriend = Npc(
        "king_grubnik", "King Grubnik", "The goblin king who can read", Who.GOBLIN,
        "Grubnik was King of the Goblins, and ashamed that he could not read the signs. Since the hero taught him his letters, he reads every sign in Mossbrook out loud, twice.",
        "Hello, my teacher! Listen: M for Mossbrook! I read that one all by myself.",
        listOf(Start("hub")),
        listOf(
            n(
                "hub", "I read every sign in the village now, and some of them twice. Shall I come along? I am very good at letters now.",
                listOf(
                    o("Ask Grubnik to come along", "talk_help", "join", listOf(Effect.Join("king_grubnik"), Effect.Relation("king_grubnik", 1))),
                    o("Ask him to read a sign", "talk_ask", "read"),
                    bye(),
                ),
            ),
            n("read", "That one says B, for bakery. And that one says P, for pond. Reading is the best thing a king can do!", listOf(o("Well done!", "talk_yes", "hub"))),
            n("join", "A king on an adventure! If there is a letter to find, ask me. I will sound it out.", listOf(bye("Let's go!"))),
        ),
        helpsWith = Skill.LETTERS,
        helpLine = "I know that sound! It is not that letter. Let me cross it out.",
        spareLine = "Let me sound this one out. I can read now, you know! There. That is the letter.",
        presentWhen = befriended("grubnik", "goblin_king"),
    )

    override val npcs = listOf(snig, grubnikFriend)

    val arc = Arc(
        id = "goblin_king",
        title = "The Goblin King Who Couldn't Read",
        summary = "All the road signs in Whisperwood are gone, and little green footprints lead off to the western hills.",
        clues = listOf(Clue("knows_grubnik_ashamed", "Snig told us King Grubnik cannot read the signs, and he is ashamed. That is why he took them.")),
        lairId = "lair_goblin_throne",
        keyDungeonId = "goblin_den",
        keyItemId = "letter_sign",
        setup = listOf(
            "Professor Hoot gives you a brand new book with empty pages. <elder>The Storybook is whole again, little adventurer. This new book is yours. Your own adventures will write its pages.",
            "<elder>And here is the first one. Every road sign in Whisperwood has vanished! Travellers are lost, and little green footprints lead away to the western hills.",
            "<pet>Green footprints? That sounds like goblins!",
        ),
        returnSetup = listOf("The road signs are gone again! <pet>Those green footprints again. Let's go back to the hills."),
        sealed = "A great door of signs blocks the way to the throne. <pet>A sign with a letter on it might open it. The goblins keep them in the Goblin Den.",
        keyFound = "<pet>A sign with a picture and one big letter! Let's take it up to the throne.",
        gateOpens = "You hold up the sign, and the door of signs creaks open, all the way up to a wobbly throne.",
        moments = listOf(
            Moment("mossbrook", "The signpost in the middle of Mossbrook is gone. Only a hole is left, and a little green footprint. <pet>Somebody took the whole signpost!"),
            Moment("old_bridge", "The sign on the bridge is gone too, and green footprints lead away to the west. <pet>They are going toward the hills."),
            Moment("meadow", "In the meadow, a trail of signs has been dropped in the grass, all pointing west. <pet>The goblins dropped some. The Den must be that way."),
            Moment("goblin_den", "The Goblin Den is stuffed full of road signs: signs to Mossbrook, signs to the bridge, signs to everywhere. <pet>So this is where they all went!"),
        ),
        variants = listOf(
            Variant(
                "ashamed",
                "Grubnik hides behind a huge pile of signs, holding one upside down. <goblin>Go away! I am the king, and the signs are mine! And do not look at me. I am not reading. I am just holding.",
                "You win the signs back, and Grubnik sits on his empty throne and sulks. <goblin>Fine. Take them. I did not want them anyway. <narrator>The signs go back up all over Whisperwood. <pet>I hope somebody helps him one day.",
                "You sit down beside Grubnik and show him the letters, one sound at a time. <goblin>B. B for bridge! I read it! I read my first sign! <narrator>He puts every sign back himself, the right way up. <pet>You are a good teacher!",
                afterword = "Professor Hoot writes the first page of your new book: the day you taught a goblin king to read. <pet>Our very own story!",
            ),
            Variant(
                "crown_of_signs",
                "King Grubnik wears a crown made of road signs, and a cape made of more road signs. <goblin>Look at my crown! Is it not the biggest crown? Do not ask what the signs say. A king does not have to say.",
                "You win back every sign in his crown, and Grubnik stomps off in a huff. <goblin>Now I am a king with no crown! <narrator>The signs go home, and the travellers find their way again. <pet>He looked a bit sad.",
                "You help Grubnik sound out the letters on his crown, one, two, three. <goblin>M for Mossbrook! And B for bridge! I can read my own crown! <narrator>He gives every sign back, and makes himself a new crown out of paper. <pet>A crown he can read!",
                afterword = "Professor Hoot writes the first page of your new book: the goblin king who learned to read. <pet>Our very own story!",
            ),
        ),
        climax = Climax.BossChoice(
            bossId = "grubnik",
            ask = "What will you do about King Grubnik?",
            fightLabel = "Win the signs back",
            peaceLabel = "Help Grubnik read",
            peaceSteps = listOf(
                PeaceStep(
                    Skill.LETTERS, "<goblin>This sign has a picture of a bridge. What letter does bridge start with?", "<goblin>B! B for bridge!",
                    skippedBy = "knows_grubnik_ashamed",
                    skipNote = "<goblin>Snig told you? Oh. So you know I cannot read. And you are not laughing. Then let us start with the hard ones.",
                ),
                PeaceStep(Skill.LETTERS, "<goblin>Now this one, with the picture of a mill. Which letter?", "<goblin>I can hear it! M!"),
                PeaceStep(Skill.LETTERS, "<goblin>And the last one, my very own sign. Help me find the letter.", "<goblin>I read it! I read it all by myself!"),
            ),
        ),
    )

    override val arcs = listOf(arc)
}

/**
 * Rascal in Disguise. A masked pie thief is loose in Pennywhistle. Three suspects each wear something the thief wore (a red
 * scarf, a feather, a mask: Tinker Dob, Lady Plume and Zig), and a same-or-different puzzle clears each one. In the Bakery Cellars the thief is Rascal the Fox, hungry, with hungry cubs.
 */
object RascalPack : ContentPack {
    override val id = "rascal_disguise"

    override val locations = listOf(
        Location(
            "bakery_cellars", "The Bakery Cellars", LocationKind.DUNGEON, 0.38f, 0.78f,
            "Under the market, the bakery's cellars are full of flour sacks and pie racks.",
            guardian = "flour_ghost", puzzles = listOf(Skill.SAME_DIFFERENT, Skill.ORDINALS, Skill.SAME_DIFFERENT), shownWhen = only("rascal_disguise"),
        ),
        Location(
            "lair_pie_cellar", "The Pie Cellar", LocationKind.LAIR, 0.55f, 0.80f,
            "The coolest, darkest cellar, where the pies are kept, and something is munching.",
            theme = "bakery_cellars", shownWhen = only("rascal_disguise"),
        ),
    )

    override val roads = listOf(
        Road("pennywhistle", "bakery_cellars", Terrain.ROAD, 0),
        Road("bakery_cellars", "lair_pie_cellar", Terrain.ROAD, 1),
        Road("fishers_dock", "lair_pie_cellar", Terrain.ROAD, 1),
    )

    override val items = listOf(
        Item("thief_mask", "Thief's Mask", ItemKind.QUEST, "A little black mask, dusty with flour and crumbs."),
        Item("berry_pie", "Berry Pie", ItemKind.CONSUMABLE, "A warm berry pie from the Pennywhistle bakery. It heals a lot.", price = 8, use = BattleUse.HEAL, power = 14),
    )

    override val monsters = listOf(
        Monster(
            "flour_ghost", "Flour Ghost", Tier.MINI_BOSS, 32, 5, listOf(Skill.COUNTING, Skill.COLORS, Skill.PATTERNS), Who.SPOOK,
            "A white shape rises out of a flour sack. <spook>Whooo! I am a ghost! Or a sack of flour. One of those.",
            "The flour ghost sneezes itself away. [sneeze] <spook>Bless me! Here, the thief dropped this.",
            "The flour ghost puffs flour everywhere, and you cough your way back up the stairs.",
            coins = 10..16, drops = listOf(Drop("thief_mask", 100)), roams = false,
        ),
        Monster(
            "masked_thief", "The Masked Pie Thief", Tier.BOSS, 54, 7, listOf(Skill.COUNTING, Skill.PATTERNS, Skill.COLORS, Skill.NUMBERS), Who.SNEAK,
            "A fox in a little black mask spins round with a pie in each paw. <sneak>Pies? What pies? I see no pies.",
            "The thief drops the pies and pulls off the mask. It is Rascal the Fox! <sneak>All right, you caught me.",
            "The thief throws a pie, splat, and you sit down covered in berries.",
            coins = 18..26, drops = listOf(Drop("berry_pie", 70)), roams = false,
        ),
    )

    private fun suspect(id: String, name: String, title: String, who: Who, wears: String, backstory: String, intro: String, cleared: String) = Npc(
        id, name, title, who, backstory, intro,
        listOf(Start("cleared", Cond.Flag(cleared)), Start("hub")),
        listOf(
            n(
                "hub", "Everybody keeps looking at my $wears. I am not the pie thief!",
                listOf(o("Look closely", "talk_puzzle", "look"), bye()),
            ),
            n(
                "look", "Look at my $wears, and the one the thief dropped. Are they the same?",
                listOf(
                    o(
                        "Spot the difference", "talk_think", null,
                        listOf(Effect.Puzzle("RIDDLE", "not_me", "hub", skill = Skill.SAME_DIFFERENT, ask = "Look carefully. Which one is different?")),
                    ),
                ),
            ),
            n("not_me", "You see? They are different! It was not me. The thief had a little black mask, too.", listOf(bye()), listOf(Effect.SetFlag(cleared))),
            n("cleared", "Thank you for looking so carefully. I hope you catch that pie thief!", listOf(bye())),
        ),
        presentWhen = only("rascal_disguise"),
    )

    override val npcs = listOf(
        suspect(
            "tinker_dob", "Tinker Dob", "Pot mender", Who.TOWNSMAN, "red scarf",
            "Dob mends pots and pans in the market, and always wears a long red scarf. The pie thief wore a red scarf too.",
            "Clang, clang! Got a pot with a hole in it? I am Dob.", "dob_cleared",
        ),
        suspect(
            "lady_plume", "Lady Plume", "Hat maker", Who.TOWNSWOMAN, "feather",
            "Lady Plume makes the fanciest hats in Pennywhistle, with the tallest feathers. The pie thief had a feather too.",
            "Darling! Do you like my hat? I made it myself.", "plume_cleared",
        ),
    )

    val arc = Arc(
        id = "rascal_disguise",
        title = "Rascal in Disguise",
        summary = "A masked thief is stealing pies from the Pennywhistle bakery. Three people in town wear things the thief wore.",
        clues = listOf(
            Clue("dob_cleared", "Tinker Dob's red scarf is different from the thief's. It was not Dob."),
            Clue("plume_cleared", "Lady Plume's feather is different from the thief's. It was not Lady Plume."),
            Clue("zig_cleared", "Zig's mask has stars on it, and the thief's does not. It was not Zig."),
        ),
        lairId = "lair_pie_cellar",
        keyDungeonId = "bakery_cellars",
        keyItemId = "thief_mask",
        setup = listOf(
            "<elder>Little adventurer, the baker in Pennywhistle has a mystery. Every morning she puts her pies on the windowsill to cool, and every morning they are gone!",
            "<elder>Somebody saw the thief: a little mask, a red scarf, and a feather. Three people in the market wear one of those. Will you find out who it is?",
            "<pet>A pie mystery! I love pie.",
        ),
        returnSetup = listOf("The pies are vanishing again! <pet>Somebody in a mask, again. Let's go and look."),
        sealed = "The door to the pie cellar is locked tight. <pet>We need a clue first. Let's look in the Bakery Cellars.",
        keyFound = "<pet>A little black mask, covered in crumbs! The thief must be close.",
        gateOpens = "You follow a trail of crumbs and paw prints to the coolest, darkest cellar of all.",
        moments = listOf(
            Moment("pennywhistle", "The bakery window is empty, and there are crumbs on the sill, and a little paw print. <pet>A paw print! The thief has paws."),
            Moment("bakery_cellars", "Paw prints lead down the cellar stairs, between the flour sacks. <pet>Let's follow them. Quietly!"),
            Moment("fishers_dock", "Finn says he saw a fox carrying three pies past the dock last night. <pet>A fox! I wonder which fox."),
        ),
        variants = listOf(
            Variant(
                "hungry_cubs",
                "In the pie cellar, a fox in a little black mask is sharing a pie with three tiny fox cubs. <sneak>Oh! You found us. Please do not be cross. My cubs were so hungry.",
                "You chase the fox out of the cellar, and the pies go back to the bakery. <narrator>Rascal and his cubs run off into the woods. <pet>I hope they find something to eat.",
                "You help Rascal take off his mask and say sorry to the baker. <sneak>I am sorry I took your pies. <narrator>The baker gives him a job carrying pies, and pays him in pies. The cubs are never hungry again. <pet>That was the best ending!",
                afterword = "A new page goes into your book: the day you caught a pie thief, and helped him say sorry.",
            ),
            Variant(
                "birthday_pies",
                "A fox in a little black mask sits on a pile of pies. <sneak>Shh! It is my cubs' birthday, and I wanted to give them a party. But I had no coins for pies.",
                "You chase the fox out, and the pies go back to the baker. <narrator>The cubs have no party this year. <pet>Next year, maybe we can bring them a cake.",
                "You help Rascal tell the baker the truth. <sneak>It is for my cubs' birthday. I am sorry. <narrator>The baker laughs and bakes the cubs a birthday pie with candles on it. <pet>Happy birthday, little foxes!",
                afterword = "A new page goes into your book: the birthday of the three fox cubs.",
            ),
        ),
        climax = Climax.BossChoice(
            bossId = "masked_thief",
            ask = "What will you do about the pie thief?",
            fightLabel = "Chase the pie thief",
            peaceLabel = "Talk to the pie thief",
            peaceSteps = listOf(
                PeaceStep(
                    Skill.SAME_DIFFERENT, "<sneak>If you want to talk, first look at these two pies. Which one is different?", "<sneak>You have sharp eyes.",
                    skippedBy = "dob_cleared",
                    skipNote = "<sneak>You already spotted Dob's scarf was different. You have sharp eyes. I will not test them again.",
                ),
                PeaceStep(Skill.COUNTING, "<sneak>I have some shiny gems saved up, to pay the baker back for her pies. Help me count them.", "<sneak>That is right. Every gem goes to the baker."),
                PeaceStep(Skill.MORE_FEWER, "<sneak>Now, which basket has more, for the baker?", "<sneak>The baker gets the big basket. I am sorry, baker."),
            ),
        ),
    )

    override val arcs = listOf(arc)
}

/**
 * The Great Race: all of Whisperwood races around the lake, stop by stop, and near the finish a friend trips. There is
 * no lair and no boss: the child chooses to win, or to stop and help, and both are good endings.
 */
object RacePack : ContentPack {
    override val id = "great_race"

    override val locations = listOf(
        Location(
            "lair_finish", "The Finish Line", LocationKind.LAIR, 0.60f, 0.92f,
            "A ribbon stretched across the path by the lake, and a crowd cheering on both sides.",
            theme = "lake_race", shownWhen = only("great_race"),
        ),
    )

    override val roads = listOf(
        Road("fishers_dock", "lair_finish", Terrain.ROAD, 0),
        Road("sunken_crypt", "lair_finish", Terrain.ROAD, 1),
    )

    override val items = listOf(
        Item("race_bib", "Race Bib", ItemKind.EQUIPMENT, "A racer's bib with a big number on it. You feel faster already.", price = 5, slot = Slot.BODY, hp = 2),
    )

    private val pim = Npc(
        "herald_pim", "Herald Pim", "The race herald", Who.TOWNSMAN,
        "Pim blows the trumpet for every big day in Whisperwood, and the Great Race is the biggest day of all.",
        "Ta-ra! I am Herald Pim. Are you racing today?",
        listOf(Start("racer", Cond.Flag("run:race_bib")), Start("hub")),
        listOf(
            n(
                "hub", "Every racer needs a number. Can you find racer number four for me first?",
                listOf(
                    o(
                        "Find the racer", "talk_puzzle", null,
                        listOf(Effect.Puzzle("RIDDLE", "bib", "hub", skill = Skill.ORDINALS, ask = "The racers are standing in a line.")),
                    ),
                    bye(),
                ),
            ),
            n("bib", "Well spotted! Here is your own bib. Now run, run, run!", listOf(bye("Off we go")), listOf(Effect.Give("race_bib"), Effect.SetFlag("run:race_bib"))),
            n("racer", "Go, go, go! Round the lake, past the falls and the dock, to the finish line!", listOf(bye("Off we go"))),
        ),
        presentWhen = only("great_race"),
    )

    override val npcs = listOf(pim)

    val arc = Arc(
        id = "great_race",
        title = "The Great Race",
        summary = "It is the day of the Great Race around the lake. Everybody is running: Pennywhistle, Whispering Falls, Fishers' Dock, and then the finish line.",
        lairId = "lair_finish",
        setup = listOf(
            "A trumpet sounds over camp. Ta-ra! <townsman>Hear ye, hear ye! Today is the Great Race, all the way round the lake!",
            "<elder>Everybody is running, little adventurer, and all your friends have signed up. Start at Pennywhistle, run past the falls and the dock, and cross the finish line.",
            "<pet>A race! I am going to flap so fast!",
        ),
        returnSetup = listOf("Ta-ra! It is race day again! <pet>Round the lake we go!"),
        sealed = "The finish line is up ahead, but the race goes the whole way round first. <pet>Pennywhistle, the falls, and the dock. Let's run!",
        gateOpens = "You race round the last bend by the lake, and the finish line is right in front of you.",
        moments = listOf(
            Moment(
                "pennywhistle", "The racers line up in Pennywhistle market square with numbers on their bibs, and the crowd cheers. Before the lake, everybody runs laps of the square. <pet>Ready, steady, go! Count the laps!",
                effects = listOf(Effect.Puzzle("RIDDLE", null, null, skill = Skill.COUNTING, ask = "Every time you run round the square, you drop a stone in the herald's bucket. Count your laps!")),
            ),
            Moment(
                "whispering_falls", "At the falls, the racers splash through the shallow pool. Two groups run ahead.",
                effects = listOf(Effect.Puzzle("RIDDLE", null, null, skill = Skill.MORE_FEWER, ask = "Which group has more racers?")),
            ),
            Moment(
                "fishers_dock", "At the dock, Finn calls out the places. <pet>Who is in front? Who is behind?",
                effects = listOf(Effect.Puzzle("RIDDLE", null, null, skill = Skill.ORDINALS, ask = "The racers run past the dock, one after another.")),
            ),
        ),
        variants = listOf(
            Variant(
                "wren_trips",
                "The finish line is so close! But behind you, there is a bump and a little cry. Wren has tripped over a root, and she is sitting in the mud, holding her knee. <pet>Oh no! Wren fell down!",
                fightEnd = "",
                peaceEnd = "",
            ),
            Variant(
                "kit_trips",
                "You can see the finish ribbon now! But behind you, Kit the beaver slips on a wet stone and tumbles over, splash. <pet>Oh no! Kit fell down!",
                fightEnd = "",
                peaceEnd = "",
            ),
        ),
        climax = Climax.Circuit(
            stops = listOf("pennywhistle", "whispering_falls", "fishers_dock"),
            ask = "Your friend has fallen down. What will you do?",
            endings = listOf(
                Climax.Ending(
                    "hub_peace", "Stop and help your friend",
                    "You run back and help your friend up, and you cross the finish line together, last of all. Everybody cheers the loudest cheer of the day, and the herald hangs a medal round both your necks. Then your friend gives you a ribbon that says Best Friend. <pet>Last, but the best!",
                    "peace",
                ),
                Climax.Ending(
                    "hub_enter", "Keep running to the finish",
                    "You run as fast as you can and break the ribbon. You win the Great Race! Everybody cheers, and you get a shiny gold medal. And there is your friend, limping over the line with a big smile. <pet>You won! And look, they are all right.",
                    "win",
                ),
            ),
        ),
    )

    override val arcs = listOf(arc)
}

/** Winter is the season of the Winter Market and the Lost Baby Dragon. */
private val winter: Cond = Cond.Season("winter")

/**
 * The Winter Market. The first snow falls, the camp turns white, and the winter road appears in the north. The Moon Wolf
 * guards it and won't let the market open: it is lonely on the long night. Stalls sell gifts for coins.
 */
object WinterPack : ContentPack {
    override val id = "winter_market"

    override val locations = listOf(
        Location(
            "winter_market", "The Winter Market", LocationKind.TOWN, 0.80f, 0.26f,
            "Snowy stalls with striped roofs, all lit with little lanterns.",
            residents = listOf("knitter_nan", "great_moon_wolf"), shops = listOf("winter_stalls"), shownWhen = winter,
        ),
        Location(
            "frost_hollow", "Frost Hollow", LocationKind.DUNGEON, 0.72f, 0.11f,
            "An icy hollow where the floor is as slippery as glass, and icicles ring like bells.",
            guardian = "ice_crab", puzzles = listOf(Skill.COUNTING, Skill.PATTERNS, Skill.COINS), shownWhen = winter,
        ),
        Location(
            "lair_moon_hill", "Moon Hill", LocationKind.LAIR, 0.90f, 0.07f,
            "A snowy hilltop under a huge round moon, where the winter road begins.",
            theme = "frost_hollow", shownWhen = only("winter_market"),
        ),
    )

    override val roads = listOf(
        Road("lantern_hollow", "winter_market", Terrain.ROAD, 0, shownWhen = winter),
        Road("windy_pass", "winter_market", Terrain.MOUNTAIN, 1, shownWhen = winter),
        Road("winter_market", "frost_hollow", Terrain.FOREST, 1, shownWhen = winter),
        Road("frost_hollow", "lair_moon_hill", Terrain.MOUNTAIN, 1),
        Road("inkwell_cellars", "lair_moon_hill", Terrain.FOREST, 2),
    )

    override val items = listOf(
        Item("snowflake_charm", "Snowflake Charm", ItemKind.QUEST, "A snowflake made of ice that never melts. It sparkles like the moon."),
        Item("gift_box", "Gift Box", ItemKind.QUEST, "A little box wrapped in paper and tied with a bow."),
        Item("yarn_ball", "Ball of Yarn", ItemKind.QUEST, "A soft ball of striped yarn from Nan's stall."),
        Item("woolly_hat", "Woolly Hat", ItemKind.EQUIPMENT, "A warm woolly hat with a bobble on top.", price = 7, slot = Slot.HEAD, hp = 3),
        Item("snow_coat", "Snow Coat", ItemKind.EQUIPMENT, "A thick puffy coat for the coldest days.", price = 16, slot = Slot.BODY, defense = 2, hp = 2),
        Item("snow_boots", "Snow Boots", ItemKind.EQUIPMENT, "Fluffy boots that never slip on the ice.", price = 10, slot = Slot.FEET, defense = 1, hp = 2),
    )

    override val shops = listOf(ShopDef("winter_stalls", "The Winter Stalls", "knitter_nan", listOf("woolly_hat", "snow_coat", "snow_boots", "honey_cake", "berry")))

    override val monsters = listOf(
        Monster(
            "ice_crab", "Ice Crab", Tier.MINI_BOSS, 36, 6, listOf(Skill.COUNTING, Skill.NUMBERS, Skill.PATTERNS), Who.CRITTER,
            "A crab made of ice scuttles out, clack, clack. <critter>Brr! This is my hollow. Nobody slides on my ice but me!",
            "The ice crab slides away across the ice, wheee! <critter>All right, you can have my snowflake. I have lots.",
            "The ice crab pinches your nose, and you slide all the way out of the hollow.",
            coins = 12..18, drops = listOf(Drop("snowflake_charm", 100)), roams = false,
        ),
        Monster(
            "winter_wolf", "The Great Moon Wolf", Tier.BOSS, 60, 8, listOf(Skill.COUNTING, Skill.PATTERNS, Skill.NUMBERS, Skill.COLORS), Who.GROWLER,
            "The Great Moon Wolf throws back its head and howls. <growler>Nobody opens the winter road while I am alone on the long night!",
            "The Moon Wolf lies down in the snow. <growler>You are a strong one. The road is open.",
            "The Moon Wolf howls so loudly that the snow slides off the hill, and you with it.",
            coins = 20..30, drops = listOf(Drop("woolly_hat", 50)), roams = false,
        ),
    )

    private val nan = Npc(
        "knitter_nan", "Knitter Nan", "Keeper of the winter stalls", Who.GRANNY,
        "Nan knits hats and scarves for the whole kingdom, and runs the stalls at the Winter Market. This year the market cannot open, and her best scarf is not finished.",
        "Hello, dearie! Come in out of the snow. Mind the yarn.",
        listOf(Start("done", Cond.Flag("nan_pattern")), Start("hub")),
        listOf(
            n(
                "hub", "My scarf for the Moon Wolf is nearly done, but I have lost my place in the pattern. Stripe, stripe, dot. What comes next?",
                listOf(
                    o(
                        "Finish the pattern", "talk_puzzle", null,
                        listOf(Effect.Puzzle("RIDDLE", "thanks", "hub", skill = Skill.PATTERNS, ask = "Look at the stripes and dots on the scarf.")),
                    ),
                    o(
                        "Buy a present for a friend", "talk_coin", null,
                        listOf(Effect.Puzzle("RIDDLE", "present", "hub", skill = Skill.COINS, ask = "A present costs a handful of coins. Count out the right coins to pay.")),
                        needs = listOf(Cond.NoFlag("run:present_bought")),
                    ),
                    o("Buy something warm", "talk_buy", "shop"),
                    bye(),
                ),
            ),
            n(
                "present", "Just right! Here is a present, wrapped up with a bow. The Moon Wolf has never had a present from a friend.",
                listOf(o("Thank you", "talk_yes", "hub")), listOf(Effect.SetFlag("run:present_bought"), Effect.Give("gift_box")),
            ),
            n(
                "thanks", "That is it! Stripe, stripe, dot! Here, take this little gift for the Moon Wolf. Everybody needs a present on the long night.",
                listOf(bye()), listOf(Effect.SetFlag("nan_pattern"), Effect.Give("gift_box"), Effect.Relation("knitter_nan", 2)),
            ),
            n("shop", "Something warm for the snow? Count your coins, dearie.", emptyList(), listOf(Effect.Shop("winter_stalls"))),
            n(
                "done", "The scarf is done, and it is lovely. Would you like something warm too?",
                listOf(
                    o(
                        "Buy a present for a friend", "talk_coin", null,
                        listOf(Effect.Puzzle("RIDDLE", "present", "done", skill = Skill.COINS, ask = "A present costs a handful of coins. Count out the right coins to pay.")),
                        needs = listOf(Cond.NoFlag("run:present_bought")),
                    ),
                    o("Buy something warm", "talk_buy", "shop"),
                    bye(),
                ),
            ),
        ),
        shop = "winter_stalls",
    )

    /** The Great Moon Wolf, once it has friends: it waits at the Winter Market and lights the way once, in a story nobody points. */
    private val wolfFriend = Npc(
        "great_moon_wolf", "The Great Moon Wolf", "Guardian of the winter road", Who.GROWLER,
        "The Moon Wolf guards the winter road on the long nights. It used to be lonely, until the hero sat with it under the moon. Now it comes down to the market every winter to see its friends.",
        "My friend! The moon is bright tonight, and so is the market.",
        listOf(Start("hub")),
        listOf(
            n(
                "hub", "I know every road under the snow. Shall I come with you? When nobody can point the way, I can light it with the moon.",
                listOf(o("Ask the Moon Wolf to come along", "talk_help", "join", listOf(Effect.Join("great_moon_wolf"), Effect.Relation("great_moon_wolf", 1))), bye()),
            ),
            n("join", "Then let us go together. When you cannot see the way, I will light it, once.", listOf(bye("Let's go!"))),
        ),
        helpsWith = Skill.DIRECTIONS,
        helpLine = "I know this way. Not that one! Let me cross it out.",
        spareLine = "Look, the moon lights the way for you! Follow the shining road.",
        presentWhen = befriended("winter_wolf", "winter_market"),
    )

    override val npcs = listOf(nan, wolfFriend)

    val arc = Arc(
        id = "winter_market",
        title = "The Winter Market",
        summary = "The first snow has fallen. The Moon Wolf will not let the Winter Market open until somebody brings the right gifts.",
        clues = listOf(Clue("nan_pattern", "We finished Knitter Nan's pattern, and she gave us a gift for the Moon Wolf.")),
        lairId = "lair_moon_hill",
        keyDungeonId = "frost_hollow",
        keyItemId = "snowflake_charm",
        season = "winter",
        objectives = listOf(Objective.Reach("winter_market"), Objective.Get("snowflake_charm", "frost_hollow"), Objective.Reach("lair_moon_hill")),
        setup = listOf(
            "The first snow of the year falls on Hatchling Camp, soft and white. <pet>Snow! Look, it is all over my wings!",
            "<elder>The Winter Market should open tonight, little adventurer, in the north, on the winter road. But the Great Moon Wolf will not let anybody through.",
            "<elder>Some of the roads are buried in snow, so you will need to find a new way. Bring the wolf the right gifts.",
        ),
        returnSetup = listOf("The snow is back, and the Winter Market is closed again! <pet>The Moon Wolf must be lonely again."),
        sealed = "The snowy road up Moon Hill is far too slippery to climb. <pet>We need something from Frost Hollow, and we should go to the market first.",
        keyFound = "<pet>A snowflake that never melts! It sparkles just like the moon.",
        gateOpens = "You hold up the snowflake charm, and it glows like a little moon. A path of light shines up the hill, all the way to the top.",
        moments = listOf(
            Moment("lantern_hollow", "The lanterns of Lantern Hollow wear little hats of snow. A new road leads north, between the trees. <pet>That must be the winter road!"),
            Moment("winter_market", "The Winter Market is all set up, with stalls and lanterns, but nobody can open it. Far away on Moon Hill, a wolf howls. <pet>That howl sounds so sad."),
            Moment("frost_hollow", "Icicles hang from the roof of Frost Hollow, ringing like tiny bells. <pet>Careful! The floor is as slippery as glass."),
        ),
        variants = listOf(
            Variant(
                "lonely_night",
                "On top of Moon Hill sits the Great Moon Wolf, silver in the moonlight, all alone. <growler>Go away. Tonight is the longest night of the year, and I have nobody to spend it with. If I am alone, everybody can be alone.",
                "You win against the Moon Wolf, and it slinks away into the snow. <narrator>The market opens anyway, with music and lanterns. <pet>I hope the wolf is not too lonely.",
                "You give the Moon Wolf a gift, and you sit with it under the moon. <growler>A present? For me? <narrator>It walks down to the market with you, and the whole market sings it a song. The longest night is not lonely anymore. <pet>Everybody needs a friend in winter.",
                afterword = "A new page goes into your book: the longest night, and the wolf who found friends. And somewhere far away, the baby dragon looks up at the snowy mountains for a long, long time.",
            ),
            Variant(
                "lost_moon",
                "The Great Moon Wolf paces round and round the hilltop. <growler>The moon is hiding behind the clouds, and I cannot find my way without it. Nobody goes down the winter road until the moon comes back!",
                "You win, and the Moon Wolf runs off into the dark. <narrator>The market opens, and the lanterns light the road instead. <pet>I hope it finds the moon.",
                "You hold up the snowflake charm, and it shines like a little moon. <growler>The moon! You brought me a moon of my own! <narrator>The Moon Wolf leads you all down the winter road, and the market opens with music and lanterns. <pet>A moon for a moon wolf!",
                afterword = "A new page goes into your book: the wolf who lost the moon. And far away, the baby dragon looks up at the snowy mountains, as if it remembers something.",
            ),
        ),
        climax = Climax.BossChoice(
            bossId = "winter_wolf",
            ask = "What will you do about the Moon Wolf?",
            fightLabel = "Howl louder than the wolf",
            peaceLabel = "Sit with the Moon Wolf",
            peaceSteps = listOf(
                // A present for every friend: everyone the hero has made friends with sends one up the hill.
                PeaceStep(
                    Skill.COUNTING, "You bring out a present for every friend you have made, one after another, each with a shiny gem on its bow. <growler>Presents? For me? Count them with me.",
                    "<growler>So many presents, from so many friends. I never had a present before.",
                ),
                PeaceStep(
                    Skill.PATTERNS, "<growler>The snowflakes fall in a pattern tonight. What comes next?", "<growler>You see it too!",
                    skippedBy = "nan_pattern",
                    skipNote = "<growler>Is that a present from Nan? For me? Nobody ever gave me a present. We do not need any more puzzles for that.",
                ),
                PeaceStep(Skill.MORE_FEWER, "<growler>Which side of the hill has more snow?", "<growler>That is right. Let us slide down that side together!"),
            ),
        ),
    )

    override val arcs = listOf(arc)
}

/**
 * Book Two's finale: the Lost Baby Dragon. In the middle of winter the baby dragon's bed is empty, and for the first time the
 * hero finds the way without it: nobody points, the way is said. Friends from both books each give a clue. At snowy
 * Dragon's Peak the baby dragon is curled up beside the great dragon, who found its egg in the snow.
 */
object LostDragonPack : ContentPack {
    override val id = "lost_baby_dragon"

    /** The snowy path up Dragon's Peak: the hardest of every puzzle the child knows, on the way to the top. */
    override val locations = listOf(
        Location(
            "snowy_peak", "The Snowy Peak Path", LocationKind.DUNGEON, 0.86f, 0.53f,
            "A steep, snowy path winds up the side of Dragon's Peak, past icy caves and frozen waterfalls.",
            theme = "lair_peak_winter", guardian = "frost_crab", puzzles = listOf(Skill.COUNTING, Skill.LETTERS, Skill.PATTERNS, Skill.DIRECTIONS), stretch = true,
            shownWhen = only("lost_baby_dragon"),
        ),
    )

    override val monsters = listOf(
        Monster(
            "frost_crab", "The Big Frost Crab", Tier.MINI_BOSS, 40, 7, listOf(Skill.COUNTING, Skill.PATTERNS, Skill.NUMBERS), Who.CRITTER,
            "A big crab made of snow scuttles across the path, clack, clack. <critter>Nobody goes up my mountain in the snow! Well, nobody except a little dragon.",
            "The frost crab tumbles into a snowdrift and pops out again, laughing. <critter>Go on, then. The little dragon went up that way.",
            "The frost crab flicks a snowball, and you slide all the way down the path.",
            coins = 14..20, drops = listOf(Drop("snow_boots", 30)), roams = false,
        ),
    )

    override val roads = listOf(
        Road("windy_pass", "snowy_peak", Terrain.MOUNTAIN, 1),
        Road("whispering_falls", "snowy_peak", Terrain.FOREST, 1),
        Road("snowy_peak", "lair_peak", Terrain.MOUNTAIN, 1),
    )

    /** A clue from a friend, or from someone in the friend's town. */
    private fun clue(at: String, flag: String, friend: Cond, fromFriend: String, fromTown: String) = listOf(
        Moment(at, fromFriend, needs = listOf(friend), effects = listOf(Effect.SetFlag(flag))),
        Moment(at, fromTown, needs = listOf(Cond.Not(friend)), effects = listOf(Effect.SetFlag(flag))),
    )

    private val clues = listOf(
        Objective.Part("run:clue_footprint", "pennywhistle"),
        Objective.Part("run:clue_sign", "goblin_den"),
        Objective.Part("run:clue_scorch", "lantern_hollow"),
        Objective.Part("run:clue_road", "winter_market"),
        Objective.Part("run:clue_page", "mossbrook"),
        Objective.Part("run:clue_shell", "fishers_dock"),
    )

    val arc = Arc(
        id = "lost_baby_dragon",
        title = "The Lost Baby Dragon",
        summary = "The baby dragon is missing! A trail of little scorch marks leads away into the snow, and we have to find the way on our own.",
        lairId = "lair_peak",
        season = "winter",
        guide = Guide.DIRECTIONS,
        companionLost = true,
        objectives = listOf(Objective.Gather(clues, n = 3), Objective.Clear("snowy_peak"), Objective.Reach("lair_peak")),
        setup = listOf(
            "It is the middle of winter. You wake up at camp, and the baby dragon's little bed is empty!",
            "<elder>Oh my. Little scorch marks lead away into the snow. Your baby dragon has gone off on its own, little adventurer.",
            "<elder>This time nobody can point the way. Listen carefully to which way to go, and ask your friends. They will help you.",
        ),
        returnSetup = listOf("The baby dragon's bed is empty again! <elder>Follow the scorch marks, and listen for the way."),
        sealed = "Snow blows across the mountain path, and you cannot see the way up. You need more clues from your friends first, and then the snowy path up the side of the peak.",
        gateOpens = "Your friends' clues all point the same way: up, up, up the snowy mountain, to a warm cave at the very top.",
        moments = clue(
            "pennywhistle", "run:clue_footprint", Cond.Flag("friend:masked_thief"),
            "Rascal the Fox sniffs the snow by the market. <sneak>A little dragon footprint, and another one. It went east, toward the mountains.",
            "Wren points at the snow. <child>Little footprints, with claws! They go east, toward the mountains.",
        ) + clue(
            "goblin_den", "run:clue_sign", Cond.Flag("friend:grubnik"),
            "King Grubnik holds up a sign and reads it all by himself. <goblin>D for Dragon's Peak! That is where it went. I can read it!",
            "Snig holds up a sign with a picture of a mountain on it. <goblin>A little dragon flew past, toward this one. Dragon's Peak!",
        ) + clue(
            "lantern_hollow", "run:clue_scorch", Cond.Flag("friend:bat_king"),
            "Pip flutters down. <critter>I saw a little dragon flying through the snow last night, all alone, toward the big mountain!",
            "Lumi points at the snow. Little scorch marks melt a trail through it, toward the east.",
        ) + clue(
            "winter_market", "run:clue_road", Cond.Flag("friend:winter_wolf"),
            "The Great Moon Wolf lifts its head and howls, and the moon lights up a road through the snow, all the way to Dragon's Peak. <growler>That way, my friend.",
            "Knitter Nan saw a little dragon fly over the stalls. <granny>It went toward Dragon's Peak, dearie, flapping as fast as it could.",
        ) + clue(
            "mossbrook", "run:clue_page", Cond.Flag("friend:baron_grumblewick"),
            "Baron Grumblewick is waiting by the library with a page in his hand. <baron>I wrote down everything I saw last night. A little dragon, flying east, all alone. Go to the mountain!",
            "Mayor Tilly rings her bell. <townswoman>A little dragon flew over the village last night, toward the big mountain in the east!",
        ) + clue(
            "fishers_dock", "run:clue_shell", Cond.Flag("friend:beaver_queen"),
            "Kit swims up with a shell. <child>Mama heard a little dragon crying on the river last night. It flew up the falls, toward the snowy mountain.",
            "Finn points up the river. <townsman>I saw a little dragon fly up past the falls, toward Dragon's Peak.",
        ) + listOf(
            // The baker who forgave Rascal comes with a cake, if Rascal's story ended as friends.
            Moment(
                "pennywhistle",
                "Baker Bun is at the market with a basket. <merchant>Rascal told me your baby dragon is lost! I baked you something for the journey. A dragon that is found will be hungry.",
                needs = listOf(Cond.Flag("friend:masked_thief")),
                effects = listOf(Effect.Give("berry_pie")),
            ),
            Moment("snowy_peak", "Little scorch marks melt a trail up the snowy path. <narrator>Somewhere at the very top, something small is fast asleep."),
        ),
        variants = listOf(
            Variant(
                "where_it_hatched",
                "At the top of snowy Dragon's Peak, in a warm cave, the baby dragon is curled up beside the great dragon, fast asleep. The great dragon opens one golden eye. <dragon>Shh. Your little one flew all the way here, to see where it hatched.",
                fightEnd = "",
                peaceEnd = "<dragon>Long ago, I found an egg in the snow, all alone. I kept it warm all winter. When it began to crack, I gave it to the one person I knew would take good care of it: you. <narrator>The baby dragon wakes up, and jumps into your arms. <pet>I wanted to see where I came from. But home is with you!",
                afterword = "Professor Hoot writes the last page of your book: the day the baby dragon found out where it came from, and chose to come home. The whole book is yours.",
            ),
            Variant(
                "egg_in_snow",
                "Inside the warm cave at the top of the peak, the baby dragon is sitting on an old cracked eggshell, beside the great dragon. <dragon>Hello, little friend. Your baby dragon came home to find its eggshell.",
                fightEnd = "",
                peaceEnd = "<dragon>I found this egg in the snow, the same winter I kept Wren warm. I curled around them both. When the egg began to crack, I knew it needed a friend of its own, so I gave it to you. <narrator>The baby dragon flaps up onto your shoulder. <pet>This is where I hatched. And now I want to go home, with you.",
                afterword = "Professor Hoot writes the last page of your book: where the baby dragon came from, and how it chose to come home. The whole book is yours.",
            ),
        ),
        climax = Climax.PuzzleScene(
            listOf(
                PeaceStep(Skill.DIRECTIONS, "<dragon>Before you go home, the way down the mountain is tricky in the snow. Which way do we go?", "<dragon>That is the way. You found it all by yourself."),
                PeaceStep(Skill.COUNTING, "<dragon>Your little one brought me a present of shiny gems, all the way up the mountain. Count them with me.", "<dragon>That is right. What a kind little dragon."),
                PeaceStep(
                    Skill.ORDERING, "<dragon>Now let us tell the story in order. First, long ago, there was an egg, all alone in the snow.",
                    "<dragon>Then I curled round it and kept it warm, until it cracked. And then your baby dragon came home with you. That is the story, and it has a happy ending.",
                    pictures = listOf("story_egg_snow", "story_egg_hatch", "story_dragon_home"), shown = 1,
                ),
            ),
        ),
    )

    override val arcs = listOf(arc)
}

package com.littledungeon.engine.rpg.run

import com.littledungeon.engine.model.Speech
import com.littledungeon.engine.model.Who
import com.littledungeon.engine.rpg.hero.Attribute
import com.littledungeon.engine.rpg.items.Obstacle
import com.littledungeon.engine.rpg.learn.ChallengeFactory
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.learn.SkillModules
import com.littledungeon.engine.rpg.learn.StoryOrderChallenge
import com.littledungeon.engine.rpg.learn.Thing
import com.littledungeon.engine.rpg.learn.Words
import com.littledungeon.engine.rpg.learn.Challenge
import com.littledungeon.engine.rpg.story.Climax
import com.littledungeon.engine.rpg.story.Objective
import com.littledungeon.engine.rpg.story.PeaceStep
import com.littledungeon.engine.rpg.world.Location
import com.littledungeon.engine.rpg.world.RoomKind

// ------------------------------------------------------------- dungeons

/** A dungeon: a few puzzle rooms, then its guardian, who may hold what the story needs. */
internal fun Journey.dungeon(l: Location, first: Boolean): List<JStep> {
    val s = sceneAt(l)
    val steps = mutableListOf<JStep>()
    if (first) steps += tell(s, say.arriveWild(l.name), l.blurb)
    if ("dungeon:${l.id}" in done) return steps + tell(s, say.alreadyDone(l.name))
    val choices = listOf(Choice("hub_enter", "Go in"), Choice("hub_leave", "Not now"))
    steps += JStep(Beat.Choose(s, Speech.of(say.dungeonAsk(l.name)), choices)) { reply ->
        if ((reply as? Reply.Picked)?.index == 0) enterDungeon(l) else listOf(tell(s, say.dungeonSkip()))
    }
    return steps
}

/** The rooms of a dungeon: the kinds of puzzle the hero has practised least come up most. Dealt once per journey. */
internal fun Journey.planOf(l: Location): List<RoomKind> = dungeonPlans.getOrPut(l.id) {
    RoomKind.learningRooms.sortedBy { kind ->
        val skill = kind.skill!!
        (skills.lastPracticed[skill] ?: 0L) / 60_000.0 + skills.level(skill) * 30.0 + random.nextDouble() * 120.0
    }.take(l.rooms)
}

private fun Journey.enterDungeon(l: Location): List<JStep> {
    val s = sceneAt(l)
    return listOf(tell(s, say.dungeonEnter(l.name))) + rooms(l, planOf(l), dungeonRooms[l.id] ?: 0)
}

private fun Journey.rooms(l: Location, plan: List<RoomKind>, i: Int): List<JStep> {
    if (l.puzzles.isNotEmpty()) return storyRooms(l, i)
    if (i >= plan.size) return guardian(l)
    val kind = plan[i]
    val s = roomScene(kind)
    return roomPuzzle(
        kind, s,
        solved = {
            dungeonRooms[l.id] = i + 1
            val more = coins(s, 2 + random.nextInt(4)) + if (random.nextInt(100) < 25) item(s, listOf("berry", "rusty_key", "lucky_clover", "bubble_shield").random(random)) else emptyList()
            more + tell(s.copy(mood = Mood.HAPPY), say.roomCleared(), if (i + 1 < plan.size) say.roomsLeft(plan.size - i - 1) else null) + rooms(l, plan, i + 1)
        },
        failed = {
            dungeonRooms[l.id] = i
            listOf(tell(sceneAt(l), say.thrownOut(l.name)))
        },
    )
}

/**
 * The rooms of a dungeon built for a story ([Location.puzzles]): its own puzzles, in order, all drawn in the dungeon itself. A
 * puzzle room's skill is that room's puzzle; a module's skill (pictures in order, directions) is the module's.
 */
private fun Journey.storyRooms(l: Location, i: Int): List<JStep> {
    if (i >= l.puzzles.size) return guardian(l)
    val s = sceneAt(l)
    val skill = l.puzzles[i]
    val solved = {
        dungeonRooms[l.id] = i + 1
        coins(s, 2 + random.nextInt(4)) +
            tell(s.copy(mood = Mood.HAPPY), say.roomCleared(), if (i + 1 < l.puzzles.size) say.roomsLeft(l.puzzles.size - i - 1) else null) +
            storyRooms(l, i + 1)
    }
    val failed = {
        dungeonRooms[l.id] = i
        listOf(tell(sceneAt(l), say.thrownOut(l.name)))
    }
    RoomKind.learningRooms.firstOrNull { it.skill == skill }?.let { kind -> return roomPuzzle(kind, s, solved, failed, stretch = l.stretch) }
    val module = requireNotNull(SkillModules[skill]) { "${l.id}: $skill is neither a puzzle room nor a puzzle module" }
    val intro = when (skill) {
        Skill.DIRECTIONS -> rooms.directionsRoom()
        Skill.ORDERING -> rooms.orderingRoom()
        Skill.SAME_DIFFERENT -> rooms.sameDifferentRoom()
        Skill.ORDINALS -> rooms.ordinalsRoom()
        Skill.MORE_FEWER -> rooms.moreFewerRoom()
        else -> rooms.coinsRoom()
    }
    val c = module.make(if (l.stretch) stretchLevel(skill) else level(skill), nextSeed())
    return listOf(
        tell(s, intro),
        askOnce(s, c, rooms.storyRoomOops(), rooms.storyRoomYay(), Obstacle.RIDDLE, onWin = { solved() }, onFail = { listOf(tell(s, say.failedFor(Obstacle.RIDDLE))) + failed() }),
    )
}

/** The hardest the child can do in [skill]: one level above where they are, up to the top. */
internal fun Journey.stretchLevel(skill: Skill): Int = (skills.level(skill) + 1).coerceAtMost(com.littledungeon.engine.rpg.learn.SkillBook.MAX)

/** Where a room of this kind is drawn, and who is in it. */
internal fun Journey.roomScene(kind: RoomKind): Scene =
    scene(placeOf(kind), *(if (kind == RoomKind.CRYSTAL_CAVE) arrayOf(Actor.WIZARD) else emptyArray()))

/** One room of one kind: a short scene, then its puzzle with one try. */
internal fun Journey.roomPuzzle(kind: RoomKind, s: Scene, solved: () -> List<JStep>, failed: () -> List<JStep>, stretch: Boolean = false): List<JStep> {
    val seed = nextSeed()
    fun lv(skill: Skill) = if (stretch) stretchLevel(skill) else level(skill)
    val (intro, c, oops, yay, obstacle) = when (kind) {
        RoomKind.RUNE_DOOR -> Room5(rooms.runeDoor(), ChallengeFactory.pattern(lv(Skill.PATTERNS), seed), rooms.runeOops(), rooms.runeYay(), Obstacle.RIDDLE)
        RoomKind.BRIDGE -> Room5(rooms.bridge(), ChallengeFactory.count(lv(Skill.COUNTING), seed, Thing.STONE, "How many stones are on the bridge?"), rooms.bridgeOops(), rooms.bridgeYay(), Obstacle.CROSS)
        RoomKind.CRYSTAL_CAVE -> Room5(rooms.crystalCave(), ChallengeFactory.color(lv(Skill.COLORS), seed, "", speaker = Who.WIZARD), rooms.crystalOops(), rooms.crystalYay(), Obstacle.DARK)
        RoomKind.LIBRARY -> Room5(rooms.library(), ChallengeFactory.letter(lv(Skill.LETTERS), seed, rooms.letterPurpose()), rooms.libraryOops(), rooms.libraryYay(), Obstacle.RIDDLE)
        RoomKind.TUNNEL -> Room5(rooms.tunnel(), ChallengeFactory.write(lv(Skill.TRACING), seed, rooms.writePurpose()), rooms.tunnelOops(), rooms.tunnelYay(), Obstacle.DARK)
        RoomKind.MIRROR_HALL -> Room5(rooms.mirrorHall(), ChallengeFactory.memory(lv(Skill.MEMORY), seed), rooms.mirrorOops(), rooms.mirrorYay(), Obstacle.RIDDLE)
        RoomKind.VAULT -> Room5(
            rooms.vault(),
            ChallengeFactory.add(lv(Skill.ADDITION), seed, Thing.COIN, ::vaultStory),
            rooms.vaultOops(), rooms.vaultYay(), Obstacle.LOCK,
        )
        RoomKind.STOREROOM -> Room5(rooms.storeroom(), ChallengeFactory.sort(lv(Skill.SORTING), seed), rooms.storeroomOops(), rooms.storeroomYay(), Obstacle.RIDDLE)
        RoomKind.POND -> Room5(rooms.pond(), ChallengeFactory.skipCount(lv(Skill.SKIP_COUNTING), seed), rooms.pondOops(), rooms.pondYay(), Obstacle.CROSS)
        RoomKind.MOSAIC_HALL -> Room5(rooms.mosaic(), ChallengeFactory.puzzle(lv(Skill.PUZZLES), seed), rooms.mosaicOops(), rooms.mosaicYay(), Obstacle.RIDDLE)
        // Every room a dungeon deals is named above, so a new kind fails to compile until it has a puzzle.
        RoomKind.WORKSHOP -> error("the potion workshop is not dealt as a dungeon room yet")
    }
    return listOf(tell(s, intro), askOnce(s, c, oops, yay, obstacle, onWin = { solved() }, onFail = { listOf(tell(s, say.failedFor(obstacle))) + failed() }))
}

/** The words of the vault's sum (kept apart so the voice catalog can list every one). */
internal fun vaultStory(have: Int, more: Int, missing: Boolean): String =
    if (missing) {
        "The magic purse holds ${Words.number(have + more)} coins. You have ${Words.number(have)}. How many more do you need to fill it?"
    } else {
        "${if (have == 1) "There is one coin" else "There are ${Words.number(have)} coins"} in the chest, and ${Words.number(more)} more on the floor. How many coins is that altogether?"
    }

private data class Room5(val intro: String, val c: com.littledungeon.engine.rpg.learn.Challenge, val oops: String, val yay: String, val obstacle: Obstacle)

/**
 * The guardian at the end of a dungeon, remembered from one adventure to the next: one made a friend (with a Friendship
 * Cookie) hands over what it keeps without a fight; one that was beaten remembers it, and wants another go.
 */
private fun Journey.guardian(l: Location): List<JStep> {
    val g = l.guardian?.let { content.monster(it) } ?: return finishDungeon(l)
    val s = sceneAt(l)
    if (hasFlag("friend:${g.id}")) return listOf(tell(s.copy(npc = NpcView(g.id, g.name, g.art, g.who)), say.guardianFriend(g.name))) + finishDungeon(l)
    val ahead = if (hasFlag("rival:${g.id}")) say.guardianRival(g.name) else say.guardianAhead()
    // Every guardian can be won over with a Friendship Cookie.
    return listOf(tell(s, ahead)) + battle(
        g.copy(befriendable = true), s.place,
        onWin = {
            setFlag("rival:${g.id}")
            finishDungeon(l)
        },
        onBefriend = {
            clearFlag("rival:${g.id}")
            setFlag("friend:${g.id}")
            finishDungeon(l)
        },
    )
}

private fun Journey.finishDungeon(l: Location): List<JStep> {
    done += "dungeon:${l.id}"
    val s = sceneAt(l).copy(mood = Mood.HAPPY)
    val steps = mutableListOf<JStep>()
    // What the story needs from here is always here, even if the guardian did not drop it.
    for (o in arc.objectives) if (o is Objective.Get && o.from == l.id && !hero.has(o.itemId)) {
        steps += item(s, o.itemId)
        if (o.itemId == arc.keyItemId && arc.keyFound.isNotEmpty()) steps += tell(s, arc.keyFound)
    }
    steps += loot(s)
    steps += tell(s, say.dungeonDone(l.name))
    return steps
}

// ------------------------------------------------------------- the lair

/** The scene of the end of the story: the boss, or the person setting the last puzzles. */
private fun Journey.climaxScene(l: Location): Scene {
    val s = sceneAt(l)
    arc.bossId?.let { id -> content.monster(id)?.let { b -> return s.copy(npc = NpcView(b.id, b.name, b.art, b.who)) } }
    val speaker = (arc.climax as? Climax.PuzzleScene)?.speaker?.let { content.npc(it) }
    return if (speaker != null) s.copy(npc = view(speaker)) else s
}

internal fun Journey.lairArrival(l: Location): List<JStep> {
    val s = sceneAt(l)
    val steps = mutableListOf(tell(s, say.arriveWild(l.name), l.blurb))
    // Everything before the last step (reaching here) must be done first.
    if (!readyForClimax()) return steps + tell(s, arc.sealed)
    // The lost baby dragon is here: from now on it is with the hero again.
    if (arc.companionLost) runFlags += Journey.PET_FOUND
    if ("run:gate" !in runFlags) {
        runFlags += "run:gate"
        steps += tell(s, arc.gateOpens)
    }
    val scene = climaxScene(l)
    // A finale counts the rivals of the book, gently: a Shadow cloud for each, cleared with one puzzle, whatever is answered.
    val clouds = arc.clouds.filter { holds(it.needs) }.map { it.step }
    if (clouds.isNotEmpty() && "run:clouds" !in runFlags) {
        runFlags += "run:clouds"
        return steps + climaxPuzzles(l, clouds, 0, s, voice = null) { climax(l, scene) }
    }
    return steps + climax(l, scene)
}

/** The end of the story itself, once the way into the lair is open. */
private fun Journey.climax(l: Location, scene: Scene): List<JStep> {
    val steps = mutableListOf<JStep>()
    when (val c = arc.climax) {
        is Climax.BossChoice -> steps += bossChoice(l, c, scene)
        is Climax.PuzzleScene -> {
            steps += tell(scene, variant.meeting)
            steps += climaxPuzzles(l, c.steps, 0, scene) { ending(l, "done", variant.peaceEnd) }
        }
        is Climax.Circuit -> {
            steps += tell(scene, variant.meeting)
            val choices = c.endings.map { Choice(it.icon, it.label) }
            steps += JStep(Beat.Choose(scene, Speech.of(c.ask), choices)) { reply ->
                val e = c.endings[((reply as? Reply.Picked)?.index ?: 0).coerceIn(c.endings.indices)]
                if (e.kind == "peace") gain(Attribute.KINDNESS, 10) else gain(Attribute.COURAGE, 10)
                ending(l, e.kind, e.says)
            }
        }
    }
    return steps
}

private fun Journey.bossChoice(l: Location, c: Climax.BossChoice, bossScene: Scene): List<JStep> {
    val boss = content.monster(c.bossId)!!
    val steps = mutableListOf<JStep>()
    // A boss made a friend in an earlier adventure asks for help instead of a fight; one who was beaten remembers it.
    if (hasFlag("friend:${boss.id}") && c.friendMeeting != null) {
        steps += tell(bossScene, c.friendMeeting)
        val asks = c.friendSteps.ifEmpty { c.peaceSteps }
        steps += climaxPuzzles(l, asks, 0, bossScene) { ending(l, "peace", c.friendEnd ?: variant.peaceEnd) }
        return steps
    }
    steps += tell(bossScene, if (hasFlag("rival:${boss.id}")) c.rivalMeeting ?: variant.meeting else variant.meeting)
    val choices = listOf(Choice("hub_fight", c.fightLabel), Choice("hub_peace", c.peaceLabel))
    steps += JStep(Beat.Choose(bossScene, Speech.of(c.ask), choices)) { reply ->
        if ((reply as? Reply.Picked)?.index == 1) {
            gain(Attribute.KINDNESS, 10)
            climaxPuzzles(l, c.peaceSteps, 0, bossScene) { ending(l, "peace", variant.peaceEnd) }
        } else {
            gain(Attribute.COURAGE, 10)
            // A boss won over in the fight (a Friendship Cookie for the Dragon) ends the story as a friend, not as a beaten rival.
            battle(boss, l.let { sceneAt(it).place }, onWin = { ending(l, "fight", variant.fightEnd) }, onBefriend = { ending(l, "peace", variant.peaceEnd) })
        }
    }
    return steps
}

/** Who is at the party after the ending: each guest whose [com.littledungeon.engine.rpg.story.Guest.needs] holds, as they look. */
internal fun Journey.guestsNow(): List<NpcView> = arc.guests.filter { it.needs == null || holds(it.needs) }.mapNotNull { g ->
    val v = content.npc(g.id)?.let { view(it) } ?: content.monster(g.id)?.let { NpcView(it.id, it.name, it.art, it.who) }
    if (g.art != null) v?.copy(art = g.art) else v
}

/** The puzzles at the end of a story, peaceful and forgiving, because this is talking. Then [end]. */
private fun Journey.climaxPuzzles(l: Location, steps: List<PeaceStep>, i: Int, s: Scene, voice: Who? = s.npc?.who, end: () -> List<JStep>): List<JStep> {
    if (i >= steps.size) return end()
    val step = steps[i]
    // Something learned along the road can spare the hero a puzzle: they already understand.
    if (step.skippedBy != null && hasFlag(step.skippedBy)) {
        return listOfNotNull(step.skipNote?.let { tell(s, it) }) + climaxPuzzles(l, steps, i + 1, s, voice, end)
    }
    // A friend in the party who knows this kind of puzzle solves one of them, once an adventure (Ruby puts pictures in order).
    // Never the first: the child always does some of the ending.
    if (i > 0) partyHelper(step.skill)?.takeIf { it.spareLine != null }?.let { friend ->
        runFlags += "helped:${friend.id}"
        return listOf(tell(s, step.intro, "<${friend.who.tag}>${friend.spareLine}", step.yay)) +
            climaxPuzzles(l, steps, i + 1, s, voice, end)
    }
    val c = peaceChallenge(step, voice)
    return listOf(
        JStep(Beat.Ask(s, c, Speech.of(say.peaceOops()), Speech.of(step.yay))) { reply ->
            val r = reply as? Reply.Solved ?: Reply.Solved(1, 0, 0)
            record(c, r.tries, r.hints, r.millis)
            climaxPuzzles(l, steps, i + 1, s, voice, end)
        },
    )
}

/** The puzzle a boss sets on the peaceful way, in the boss's own voice. */
internal fun Journey.peaceChallenge(step: PeaceStep, who: Who?): Challenge = when {
    // The story's own events, in picture cards.
    step.pictures.isNotEmpty() -> StoryOrderChallenge.make(level(Skill.ORDERING), nextSeed(), step.intro, step.pictures, step.shown)
    else -> plainPeaceChallenge(step, who)
}

private fun Journey.plainPeaceChallenge(step: PeaceStep, who: Who?): Challenge = when (step.skill) {
    Skill.LETTERS -> ChallengeFactory.letter(level(Skill.LETTERS), nextSeed(), step.intro)
    Skill.PATTERNS -> ChallengeFactory.pattern(level(Skill.PATTERNS), nextSeed(), step.intro)
    Skill.COLORS -> ChallengeFactory.color(level(Skill.COLORS), nextSeed(), step.intro, "gem", speaker = who ?: Who.NARRATOR)
    Skill.NUMBERS -> ChallengeFactory.numeral(level(Skill.NUMBERS), nextSeed(), step.intro)
    Skill.COUNTING -> ChallengeFactory.count(level(Skill.COUNTING), nextSeed(), Thing.GEM, step.intro + " How many gems?")
    // A puzzle module (ordering, directions and the rest) makes its own.
    else -> SkillModules[step.skill]?.make(level(step.skill), nextSeed(), step.intro)
        // A story that asks for another kind of puzzle on the peaceful way fails here, not by quietly becoming counting.
        ?: error("${step.skill} is not a puzzle a boss can set on the peaceful way; use one of $PEACE_SKILLS")
}

/** The skills a boss can set on the peaceful way. `ContentRegistryTest` checks every story uses only these. */
val PEACE_SKILLS = setOf(Skill.LETTERS, Skill.PATTERNS, Skill.COLORS, Skill.NUMBERS, Skill.COUNTING) + SkillModules.all.keys

/**
 * The story ends ([kind] is "fight", "peace" or "done"): what is said, a page of the Storybook comes home, and what the
 * child chose is remembered. Only a boss is remembered as a friend or a rival.
 */
private fun Journey.ending(l: Location, kind: String, said: String): List<JStep> {
    val made = climaxScene(l).copy(mood = Mood.HAPPY, cleared = true)
    // A boss who becomes a friend can change how it looks (the Ink Shadow, once it has a story, is a paper sprite).
    val friendArt = (arc.climax as? Climax.BossChoice)?.friendArt?.takeIf { kind == "peace" }
    val s = if (friendArt != null) made.copy(npc = made.npc?.copy(art = friendArt)) else made
    val id = "${arc.id}_${variant.id}_$kind"
    val turned = campaign.ended(world, arc.id)
    val bossId = arc.bossId
    world = turned.world.copy(
        adventures = world.adventures + 1,
        arcsDone = world.arcsDone + (arc.id to (world.arcsDone[arc.id] ?: 0) + 1),
        lastArc = arc.id,
        endings = world.endings + id,
        // Made peace: a friend, and no longer a rival. Fought: remembered as the one who was beaten, unless already a friend.
        flags = when {
            bossId == null -> turned.world.flags
            kind == "fight" -> turned.world.flags + "rival:$bossId"
            else -> turned.world.flags - "rival:$bossId" + "friend:$bossId"
        },
    )
    gain(Attribute.COURAGE, 20)
    // The things found for the story go back with it, so the next telling has to find them again.
    for (o in arc.objectives) if (o is Objective.Get) hero = hero.take(o.itemId)
    lastEnding = id
    finishing = true
    val steps = mutableListOf(tell(s, said))
    variant.afterword?.let { words ->
        val at = arc.afterwordAt
        if (at == null) {
            steps += tell(s, words)
        } else {
            // The party: every friend made comes, and only friends. Someone who was beaten instead stays at home.
            val party = s.copy(place = Place(at), npc = null, guests = guestsNow())
            steps += tell(party, words, arc.missingGuests?.takeIf { arc.guests.any { g -> (g.needs as? com.littledungeon.engine.rpg.story.Cond.Flag)?.name?.let { hasFlag(it.replace("friend:", "rival:")) } == true } })
        }
    }
    steps += item(s, "storybook_page").take(1)
    if (turned.bookDone) {
        steps += tell(s, say.pageFound(), say.bookWhole(turned.book.pages, turned.book.title))
        steps += tell(s, turned.next?.let { say.newBook(it.title) } ?: say.lastBook())
    } else {
        steps += tell(s, say.pageFound(), say.pagesLine(turned.world.bookPages, turned.book.pages))
    }
    return steps
}

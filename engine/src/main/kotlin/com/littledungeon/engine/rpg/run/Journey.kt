package com.littledungeon.engine.rpg.run

import com.littledungeon.engine.model.Speech
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.content.Registry
import com.littledungeon.engine.rpg.hero.Attribute
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.hero.Power
import com.littledungeon.engine.rpg.hero.Progression
import com.littledungeon.engine.rpg.items.Item
import com.littledungeon.engine.rpg.items.Slot
import com.littledungeon.engine.rpg.learn.Challenge
import com.littledungeon.engine.rpg.learn.ChallengeRecord
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.ArcPicker
import com.littledungeon.engine.rpg.story.Campaign
import com.littledungeon.engine.rpg.story.Cond
import com.littledungeon.engine.rpg.story.Npc
import com.littledungeon.engine.rpg.story.Variant
import com.littledungeon.engine.rpg.world.Kingdom
import com.littledungeon.engine.rpg.world.Location
import com.littledungeon.engine.rpg.world.Road
import com.littledungeon.engine.rpg.world.Terrain
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import kotlin.random.Random

/** Stars of kindness for each point of friendship earned from a person. */
internal const val KINDNESS_PER_FRIENDSHIP = 5

/** One moment lined up to show, and what to line up after the child answers it. */
internal class JStep(val beat: Beat, val then: (Reply) -> List<JStep> = { emptyList() })

/**
 * One adventure across the kingdom of Whisperwood, from the camp to the lair. It hands out [beat]s
 * one at a time; the app shows each and calls [reply] with what the child did.
 *
 * The child picks the road at every turn, so the story is theirs: towns to shop and talk in, roads
 * with their own dangers, dungeons to explore for loot (one of them required), fights with real
 * rounds, and a boss at the end who can be beaten or befriended. Each person in the kingdom has a
 * life of their own, and what the hero does for them is remembered and can open roads, give tools,
 * or change how the story ends. See `docs/design/story-engine-plan.md`.
 *
 * The parts live in extension files (travel, towns, battles, puzzles, the lair) that share this state.
 */
class Journey(
    val seed: Long,
    startHero: Hero,
    startSkills: SkillBook,
    startWorld: WorldMemory,
    internal val clock: Clock = Clock.System,
    /**
     * Plays this story instead of the one [ArcPicker] would choose (for tests, tools, and a saved adventure resumed by a newer
     * build, which keeps the story it began). The pick is still made, so the seed's dice roll the same.
     */
    storyId: String? = null,
    /** Tells the story this way instead of the one the seed would draw (a saved adventure keeps its telling); the draw is still made. */
    variantId: String? = null,
    /** The story is drawn the way adventures saved before the story was kept in the save drew it (see [ArcPicker.pickLegacy]). */
    legacyStoryDraw: Boolean = false,
    /** Where this journey reads its stories, people, places and things: the game's content, unless a test passes its own. */
    val content: Registry = Content.registry,
) {
    /**
     * Each morning rolls fresh dice made from the seed and the day, so a journey can be picked up from any night without
     * the dice's history ([JourneyState]). Adventures saved before this keep one set of dice from start to end.
     */
    internal val nightly: Boolean = !legacyStoryDraw
    internal var random = Random(seed)
        private set
    internal val say = JourneyLines(Random(random.nextLong()))
    internal val rooms = RoomLines(Random(random.nextLong()))

    val kingdom: Kingdom = content.kingdom
    val arc: Arc = (if (legacyStoryDraw) ArcPicker.pickLegacy(startWorld, random, content.arcs) else ArcPicker.pick(startWorld, random, content.arcs, content.campaign))
        .let { picked -> storyId?.let { content.arc(it) } ?: picked }
    val variant: Variant = arc.variants.random(random).let { drawn -> arc.variants.firstOrNull { it.id == variantId } ?: drawn }

    var hero: Hero = startHero
        internal set
    var skills: SkillBook = startSkills
        internal set
    /** The books of the Storybook this journey is read from. */
    val campaign: Campaign = content.campaign

    var world: WorldMemory = campaign.settle(startWorld)
        internal set
    val records = mutableListOf<ChallengeRecord>()

    /** Friends travelling with the hero this adventure (npc ids), in the order they joined. */
    val party = mutableListOf<String>()

    internal val levelBefore = startHero.level
    internal val coinsBefore = startHero.coins
    internal val stars = mutableMapOf<Attribute, Int>()

    // ------------------------------------------------------------- where we are, and what has happened

    /** The id of the place the hero is at. */
    var here: String = kingdom.camp.id
        internal set

    val visited = mutableSetOf(kingdom.camp.id)

    /** Where the hero set off from on the road that led here, so someone who holds the way can send them back. */
    internal var cameFrom: String = kingdom.camp.id

    /** Health now; the most is [Hero.maxHp]. */
    var hp: Int = startHero.maxHp
        internal set

    internal val runFlags = mutableSetOf<String>()
    internal val opened = mutableSetOf<String>()
    internal val closed = mutableMapOf<String, Int>()
    internal var moves = 0
    internal val done = mutableSetOf<String>()
    internal val dungeonRooms = mutableMapOf<String, Int>()
    internal val walked = mutableSetOf<String>()
    internal val dungeonPlans = mutableMapOf<String, List<com.littledungeon.engine.rpg.world.RoomKind>>()
    internal var monstersBeaten = 0
    internal var faints = 0
    internal var slips = 0
    internal var finishing = false
    internal var lastEnding = ""

    /** Quests already finished before this adventure, so the quest book only cheers for the ones finished in it. */
    internal val questsDoneBefore: Set<String> = questsDone()

    /** What the hero is carrying and how they are doing, for the corner of the screen. */
    data class Bag(val hp: Int, val maxHp: Int, val coins: Int, val hasKey: Boolean, val pages: Int)

    val bag: Bag get() = Bag(hp, hero.maxHp, hero.coins, hasKey, world.bookPages)

    /** The shape of the Storybook so far: how many pages of the current book are home. */
    val pages: Int get() = world.bookPages

    /** The book being read. */
    val book get() = campaign.book(world.book)

    internal val queue = ArrayDeque<JStep>()

    var beat: Beat
        private set

    val finished: Boolean get() = beat is Beat.Finale

    /** The beats already lined up after this one, so the app can get their words ready early. */
    val upcoming: List<Beat> get() = queue.drop(1).map { shown(it.beat) }

    init {
        // Friends made in earlier adventures keep their roads open.
        content.flagRoads.forEach { (flag, roads) -> if (flag in world.flags) opened += roads }
        queue += camp()
        beat = shown(queue.first().beat)
    }

    /** A beat as the child gets it: while the baby dragon is lost, it says nothing. */
    private fun shown(b: Beat): Beat = if (petHere) b else b.withoutPet()

    /** Replaces what is lined up (for tests and tools that set up a particular moment). */
    internal fun load(steps: List<JStep>) {
        queue.clear()
        queue += steps
        beat = shown(queue.first().beat)
    }

    /** What the child has done so far, in order. With the seed and the starting hero, skills and world it rebuilds this journey: see [replay]. */
    val commands: List<Command> get() = log

    internal val log = mutableListOf<Command>()

    /** The time of the command being run, so everything that notes a time notes the same one however many times it is replayed. */
    internal var now = 0L
        private set

    internal fun setNow(at: Long) {
        now = at
    }

    /** Seconds of play so far in the day that is running, by [effortSeconds]; at [DAY_SECONDS] the party camps for the night. */
    internal var dayEffort = 0.0

    /** Which day of the journey it is, from 1. */
    var day = 1
        internal set

    fun reply(reply: Reply) {
        play(Command(reply, clock.nowMillis(), beat.signature()))
    }

    /**
     * Runs one thing the child did. Every journey, live or replayed, goes through here. A command that was made for a
     * different beat (its [Command.beat] is not this beat's signature) is not run, and this returns false.
     */
    fun play(command: Command): Boolean {
        if (finished) return false
        val signature = beat.signature()
        if (command.beat != null && command.beat != signature) return false
        log += if (command.beat == null) command.copy(beat = signature) else command
        now = command.at
        val step = queue.removeFirst()
        dayEffort += step.beat.effortSeconds()
        val follow = step.then(command.reply)
        for (s in follow.asReversed()) queue.addFirst(s)
        if (queue.isEmpty()) queue += nextAction()
        beat = shown(queue.first().beat)
        return true
    }

    /**
     * False when this journey was rebuilt from a save by a build that no longer agreed with all of it: the taps after the
     * point where they part were let go (see [replay]). The app then rewrites the save from [commands].
     */
    var replayedAll: Boolean = true
        internal set


    /**
     * Plays saved [commands] on from here. A newer build of the game may tell the same adventure a little differently: a
     * new line or scene, a line taken out, a night that falls a tap sooner or later. Those are stepped over so the child
     * carries on as close as possible to where they were. Anything else that changed ends the replay there, and the child
     * goes on from that point instead of answering a question they were never asked ([replayedAll] is then false).
     */
    internal fun replayFrom(commands: List<Command>) {
        var i = 0
        var stepped = 0
        while (i < commands.size && !finished) {
            val c = commands[i]
            when {
                play(c) -> {
                    i++
                    stepped = 0
                }
                stepped >= MAX_STEP_OVER -> break
                // Something new to listen to that the saved adventure never had: hear it and go on.
                beat.isPassive -> {
                    play(Command(Reply.Next, c.at))
                    stepped++
                }
                // Something the saved adventure listened to that this build no longer says.
                c.reply == Reply.Next && c.beat != null && isPassiveSignature(c.beat) -> {
                    i++
                    stepped++
                }
                else -> break
            }
        }
        replayedAll = i == commands.size
    }

    // ------------------------------------------------------------- what the hero can do any time
    // Internal: anything the child does must be a [Command], or a saved adventure would not replay to the same place.

    /** Puts on gear from the bag; health never goes above the new most. */
    internal fun equip(itemId: String) {
        val item = content.item(itemId) ?: return
        hero = hero.wear(item)
        hp = hp.coerceAtMost(hero.maxHp)
    }

    internal fun unequip(slot: Slot) {
        hero = hero.unwear(slot)
        hp = hp.coerceAtMost(hero.maxHp)
    }

    /** Uses a healing item out of a fight; false if it can't be used now. */
    internal fun eat(itemId: String): Boolean {
        val item = content.item(itemId) ?: return false
        if (item.use != com.littledungeon.engine.rpg.items.BattleUse.HEAL || !hero.has(itemId) || hp >= hero.maxHp) return false
        hero = hero.take(itemId)
        hp = (hp + item.power + hero.healBonus).coerceAtMost(hero.maxHp)
        return true
    }

    // ------------------------------------------------------------- helpers shared by the parts

    /** The hero, the baby dragon, and every friend in the party. */
    internal val cast: Set<Actor> get() = setOfNotNull(Actor.HERO, Actor.COMPANION.takeIf { petHere }) + party.mapNotNull { content.npc(it)?.actor }

    /** The baby dragon is with the hero: always, except in the story where it is lost, until it is found. */
    internal val petHere: Boolean get() = !arc.companionLost || PET_FOUND in runFlags

    internal fun scene(
        place: Place, vararg extra: Actor, mood: Mood = Mood.CALM, cleared: Boolean = false,
        npc: NpcView? = null, battle: BattleView? = null,
    ) = Scene(place, cast + extra, mood, cleared, npc, battle, winter, friends = friendsOnStage)

    /** Friends in the party with no place of their own on stage, drawn from their own art beside the hero. */
    internal val friendsOnStage: List<NpcView> get() = party.mapNotNull { content.npc(it) }.filter { it.actor == null }.map { view(it) }

    /** The story is set in winter. */
    internal val winter: Boolean get() = arc.season == "winter"

    /** The backdrop for where the hero is. */
    internal fun placeOf(l: Location): Place = Place(l.winterTheme?.takeIf { winter } ?: l.theme)

    internal fun view(npc: Npc) = NpcView(npc.id, npc.name, npc.art, npc.who)

    internal fun tell(scene: Scene, vararg text: String?): JStep =
        JStep(Beat.Tell(scene, text.filterNotNull().filter { it.isNotBlank() }.flatMap { Speech.of(it) }))

    internal fun gain(attribute: Attribute, amount: Int) {
        hero = hero.gain(attribute, amount)
        stars[attribute] = (stars[attribute] ?: 0) + amount
    }

    /** Skills whose first puzzle of this journey has been answered; until then the puzzle is a level easier (a warm-up). */
    internal val warmedUp = mutableSetOf<Skill>()

    /** How many puzzles of each skill have been answered this journey, so no skill takes over. */
    internal val skillUse = mutableMapOf<Skill, Int>()

    /** Wrong answers sparkle magic can still take away this journey (see [Hero.sparkleCharges]). */
    internal var sparkleLeft: Int = startHero.sparkleCharges

    /**
     * The puzzle level for a skill: what the child has reached, with the first puzzle of each skill in a
     * journey one level easier so every skill starts with a win. The hero's own level never makes puzzles
     * harder (it makes monsters tougher); only what the child shows does.
     */
    internal fun level(skill: Skill): Int {
        val reached = skills.level(skill)
        return if (skill in warmedUp) reached else (reached - 1).coerceAtLeast(1)
    }

    internal fun nextSeed() = random.nextLong()

    /** The dice for a new day, made only from the seed and the day. */
    internal fun morningDice() {
        random = Random(seed xor (day.toLong() * -0x61c8864680b583ebL))
        say.reseed(Random(random.nextLong()))
        rooms.reseed(Random(random.nextLong()))
    }

    /** Notes a finished puzzle. A failed one counts as a miss, never as a drop in level. */
    internal fun record(c: Challenge, tries: Int, hints: Int, millis: Long, failed: Boolean = false) {
        val r = ChallengeRecord(c.skill, c.kind, c.level, tries.coerceAtLeast(1), hints, millis, now, c.seed, failed)
        warmedUp += c.skill
        skillUse.merge(c.skill, 1, Int::plus)
        records += r
        skills = skills.record(r)
        gain(c.skill.attribute, if (r.firstTry) 15 else 10)
    }

    internal fun found(scene: Scene, loot: Loot, text: String): JStep = JStep(Beat.Found(scene, loot, Speech.of(text)))

    /** Coins found, with a little more for a wise hero. */
    internal fun coins(scene: Scene, base: Int, text: ((Int) -> String)? = null): List<JStep> {
        val n = (base * (100 + hero.lootBonusPercent) / 100).coerceAtLeast(if (base > 0) 1 else 0)
        if (n <= 0) return emptyList()
        hero = hero.earn(n)
        return listOf(found(scene.copy(mood = Mood.HAPPY), Loot(LootKind.COINS, n, say.coinsFound(n)), text?.invoke(n) ?: say.coinsFound(n)))
    }

    /** An item added to the bag, shown as found. */
    internal fun item(scene: Scene, itemId: String, n: Int = 1): List<JStep> {
        val item = content.item(itemId) ?: return emptyList()
        hero = hero.give(itemId, n)
        return listOf(found(scene.copy(mood = Mood.HAPPY), Loot(LootKind.ITEM, n, item.name, itemId = itemId), say.itemFound(item.name)))
    }

    internal fun heal(n: Int) {
        hp = (hp + n).coerceAtMost(hero.maxHp)
    }

    // ------------------------------------------------------------- flags and conditions

    internal fun hasFlag(name: String): Boolean = if (name.startsWith("run:")) name in runFlags else name in world.flags

    internal fun setFlag(name: String) {
        if (name.startsWith("run:")) runFlags += name else world = world.copy(flags = world.flags + name)
        content.flagRoads[name]?.let { opened += it }
    }

    internal fun clearFlag(name: String) {
        if (name.startsWith("run:")) runFlags -= name else world = world.copy(flags = world.flags - name)
    }

    internal fun relation(npcId: String): Int = world.relations[npcId] ?: 0

    /** Being good to someone is kindness: every point of friendship earns stars of it. */
    internal fun befriend(npcId: String, delta: Int) {
        val bonus = if (delta > 0 && hero.heroClass.power == Power.FRIEND_MAGNET) 1 else 0
        world = world.copy(relations = world.relations + (npcId to relation(npcId) + delta + bonus))
        if (delta > 0) gain(Attribute.KINDNESS, delta * KINDNESS_PER_FRIENDSHIP)
    }

    fun holds(c: Cond): Boolean = when (c) {
        is Cond.HasItem -> hero.count(c.itemId) >= c.n
        is Cond.Coins -> hero.coins >= c.atLeast
        // A Guardian is a magnet for friends: kind choices are always open to them.
        is Cond.Stat -> hero.statLevel(c.attribute) >= c.atLeast || (c.attribute == Attribute.KINDNESS && hero.heroClass.power == Power.FRIEND_MAGNET)
        is Cond.Flag -> hasFlag(c.name)
        is Cond.NoFlag -> !hasFlag(c.name)
        is Cond.Friend -> relation(c.npcId) >= c.atLeast
        is Cond.Chapter -> campaign.chapter(world) >= c.atLeast
        is Cond.ArcIs -> arc.id == c.arcId
        is Cond.Season -> arc.season == c.name
        is Cond.StoryDone -> c.arcId in world.arcsDone || c.arcId in world.chaptersDone
        is Cond.Not -> !holds(c.cond)
        is Cond.AnyOf -> c.conds.any { holds(it) }
    }

    internal fun holds(all: List<Cond>): Boolean = all.all { holds(it) }

    // ------------------------------------------------------------- roads

    /** What a road is like right now: opened roads are easy, others as built. */
    internal fun terrainOf(road: Road): Terrain = if (road.id in opened) Terrain.ROAD else road.terrain

    internal fun isClosed(road: Road): Boolean = (closed[road.id] ?: 0) > moves

    // ------------------------------------------------------------- the story, start to end

    private fun camp(): List<JStep> {
        val s = scene(placeOf(kingdom.camp))
        val chapter = campaign.chapter(world)
        val steps = mutableListOf<JStep>()
        // Before each adventure: which chapter of which book this is, and how many of its pages are home.
        steps += tell(s, say.chapter(chapter, arc.title))
        if (world.bookPages == 0) steps += tell(s, say.bookBegins(campaign.books.indexOf(book) + 1, book.title))
        else steps += tell(s, say.pagesLine(world.bookPages, book.pages))
        // Professor Hoot tells the setup: once he starts talking he stands in the scene, so a named speaker is always seen.
        val withHoot = content.npc("professor_hoot")?.let { s.copy(npc = view(it)) } ?: s
        var hootHere = false
        (if ((world.arcsDone[arc.id] ?: 0) > 0 && arc.returnSetup.isNotEmpty()) arc.returnSetup else arc.setup).forEach {
            if ("<elder>" in it) hootHere = true
            steps += tell(if (hootHere) withHoot else s, it)
        }
        // How the hero takes the news (Ruby's Quest: believe the knight, or go and find out). Every way goes on to the map.
        arc.opening?.let { o ->
            steps += JStep(Beat.Choose(s, Speech.of(o.ask), o.options.map { Choice(it.icon, it.label) })) { reply ->
                val picked = o.options[((reply as? Reply.Picked)?.index ?: 0).coerceIn(o.options.indices)]
                picked.flag?.let { setFlag(it) }
                listOf(tell(s, picked.says))
            }
        }
        steps += tell(JourneyStory.mapScene(this), JourneyStory.toTheMap(this, chapter))
        return steps
    }

    private fun nextAction(): List<JStep> = when {
        finishing -> finale()
        dayEffort >= DAY_SECONDS -> night()
        else -> travel()
    }

    companion object {
        /** Remembered for the adventure once the lost baby dragon is found. */
        internal const val PET_FOUND = "run:pet_found"

        /** A day of play, in seconds by [effortSeconds]: after this the party camps, a good place to put the game down. */
        const val DAY_SECONDS = 540.0

        /**
         * The journey that [commands] lead to, from the same start: the same beat, hero, skills and world as when they were
         * first played. What the child does next is stamped by [clock].
         */
        fun replay(
            seed: Long, hero: Hero, skills: SkillBook, world: WorldMemory, commands: List<Command>, clock: Clock = Clock.System,
            storyId: String? = null, variantId: String? = null, legacyStoryDraw: Boolean = false,
        ): Journey {
            val j = Journey(seed, hero, skills, world, clock, storyId, variantId, legacyStoryDraw)
            j.replayFrom(commands)
            return j
        }

        /** How many beats in a row a replay may step over before it decides the adventure changed too much to follow. */
        private const val MAX_STEP_OVER = 12
    }
}

internal object JourneyStory {
    fun mapScene(j: Journey): Scene = Scene(Place.WORLD_MAP, j.cast, winter = j.winter, friends = j.friendsOnStage)

    fun toTheMap(j: Journey, chapter: Int): String =
        "This is the kingdom of Whisperwood. You are at ${j.kingdom.camp.name}, and the story ends at ${j.kingdom.location(j.arc.lairId).name}. Many roads lead there. Visit the towns, make friends, and find what you need. Every friend you make could help!"
}

/**
 * These steps, then whatever [next] lines up once the last of them (and anything it leads to) is done.
 * [next] is only asked for then, so what it does (arriving somewhere) happens after, not before.
 */
internal fun List<JStep>.andThen(next: () -> List<JStep>): List<JStep> {
    if (isEmpty()) return next()
    val last = last()
    return dropLast(1) + JStep(last.beat) { reply -> last.then(reply) + next() }
}

/** Night falls: everyone is rested, then a new day starts at the map. */
internal fun Journey.night(): List<JStep> {
    val ending = day
    dayEffort = 0.0
    day++
    hp = hero.maxHp
    return listOf(nightStep(say.nightfall(), ending))
}

/** The night itself: when the child taps on, morning comes (with fresh dice, see [Journey.nightly]). */
internal fun Journey.nightStep(line: String, ending: Int): JStep {
    val s = scene(placeOf(kingdom.camp))
    return JStep(Beat.Night(s, Speech.of(line), ending)) {
        if (nightly) morningDice()
        listOf(tell(s.copy(mood = Mood.HAPPY), say.morning()))
    }
}

/** The XP and level bookkeeping used when an adventure ends. */
internal fun Journey.finale(): List<JStep> {
    val earned = stars.values.sum()
    val levelAfter = hero.level
    val unlocked = Progression.unlocksBetween(levelBefore, levelAfter)
    val coinsHome = (hero.coins - coinsBefore).coerceAtLeast(0)
    val said = buildList {
        add(say.finale(earned))
        if (world.bookPages > 0) add(say.pagesLine(world.bookPages, book.pages))
        if (coinsHome > 0) add(say.coinsEarned(coinsHome))
        if (monstersBeaten > 0) add(say.killsLine(monstersBeaten))
        if (levelAfter > levelBefore) add(say.levelUp(levelAfter))
        unlocked.forEach { add(it.announcement) }
    }
    val summary = Summary(
        said.flatMap { Speech.of(it) }, stars.toMap(), levelBefore, levelAfter, unlocked,
        "a page of the Storybook", lastEnding, coinsHome, world.bookPages, monstersBeaten,
    )
    return listOf(JStep(Beat.Finale(Scene(placeOf(kingdom.camp), cast, Mood.HAPPY, winter = winter), summary)))
}

/** A short list of the items that can be used now: for menus and the bag. */
val Journey.usableItems: List<Item>
    get() = hero.bag.keys.mapNotNull { content.item(it) }

package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.story.Climax
import com.littledungeon.engine.model.Speech
import com.littledungeon.engine.model.Voice
import com.littledungeon.engine.model.Who
import com.littledungeon.engine.rpg.hero.Attribute
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.hero.HeroClass
import com.littledungeon.engine.rpg.hero.Progression
import com.littledungeon.engine.rpg.learn.ChallengeFactory
import com.littledungeon.engine.rpg.learn.Coach
import com.littledungeon.engine.rpg.learn.MemoryChallenge
import com.littledungeon.engine.rpg.learn.RecipeChallenge
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.learn.Thing
import com.littledungeon.engine.rpg.items.Obstacle
import com.littledungeon.engine.rpg.story.Effect
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.run.Costume
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.JourneyLines
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Reply
import com.littledungeon.engine.rpg.run.RoomLines
import com.littledungeon.engine.rpg.run.PICK_ONE_SKILLS
import com.littledungeon.engine.rpg.run.QuestBookLines
import com.littledungeon.engine.rpg.run.questBook
import com.littledungeon.engine.rpg.run.Say
import com.littledungeon.engine.rpg.run.addStory
import com.littledungeon.engine.rpg.run.peaceChallenge
import com.littledungeon.engine.rpg.run.battleCostume
import com.littledungeon.engine.rpg.run.costumesFor
import com.littledungeon.engine.rpg.run.puzzleFor
import com.littledungeon.engine.rpg.run.vaultStory
import com.littledungeon.engine.rpg.world.Terrain
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import java.io.File
import kotlin.random.Random

/**
 * Every sentence the narrator can say. Adventures are played thousands of times with every
 * kind of hero, skill level, world and answer, and every line they speak is collected, along
 * with the screens' own lines ([Say]). The build records each one (scripts/render-voice.py),
 * so the phone plays sound files instead of making speech.
 */
object VoiceCatalog {
    /** Every sentence the content itself holds (stories, people, monsters) and the small domains, without random play. */
    fun domainSpeech(): Set<Voice.Piece.Say> {
        val out = mutableSetOf<Voice.Piece.Say>()
        enumerateDomains { lines -> Voice.pieces(lines).filterIsInstance<Voice.Piece.Say>().forEach { out += it } }
        return out
    }

    fun speech(runs: Int = 3000, seed: Int = 7): Pair<Set<Voice.Piece.Say>, Set<String>> {
        val sentences = linkedSetOf<Voice.Piece.Say>()
        val sounds = sortedSetOf<String>()
        // Sorted into pieces as it goes: thousands of adventures would not fit in memory as whole lines.
        fun hear(lines: List<Speech>) {
            for (p in Voice.pieces(lines)) {
                when (p) {
                    is Voice.Piece.Say -> sentences += p
                    is Voice.Piece.Sound -> sounds += p.id
                }
            }
        }
        // The quest book can be opened at a choice or on the map: everything it would say there.
        fun hearBook(j: Journey) {
            val book = j.questBook()
            hear(book.questsSaid)
            hear(book.bagSaid)
            book.bag.forEach { hear(it.said) }
        }
        val choices = mutableSetOf<String>()
        val r = Random(seed)
        repeat(runs) { run ->
            val hero = Hero(
                HeroClass.entries[run % HeroClass.entries.size], mapOf(Attribute.entries.random(r) to Progression.xpFor(r.nextInt(1, 13)) + 1),
                coins = r.nextInt(0, 400),
                // A bag with a few things in it, so rescues, battles and gifts all come up.
                bag = Content.items.shuffled(r).take(r.nextInt(0, 6)).associate { it.id to 1 },
            )
            val skills = SkillBook(levels = Skill.entries.associateWith { r.nextInt(1, 6) })
            // A new player, or one part of the way through a book, so every chapter of every book is played.
            val books = Content.campaign.books
            val world = if (run % 4 == 0) {
                WorldMemory()
            } else {
                val book = books[run % books.size]
                val done = book.chapters.map { it.arcId }.filter { r.nextBoolean() }.toSet()
                WorldMemory(
                    adventures = r.nextInt(1, 20), pages = r.nextInt(0, 12), book = book.id, bookPages = done.size,
                    chaptersDone = done, arcsDone = (done + books.takeWhile { it != book }.flatMap { it.arcIds }).associateWith { 1 },
                    booksDone = books.takeWhile { it != book }.map { it.id }.toSet(),
                )
            }
            val a = Journey(r.nextLong(), hero, skills, world, Clock { 0L })
            var guard = 0
            while (!a.finished && guard++ < 3000) {
                val b = a.beat
                val reply = when (b) {
                    is Beat.Tell -> {
                        hear(b.lines)
                        Reply.Next
                    }
                    is Beat.Found -> {
                        hear(b.lines)
                        Reply.Next
                    }
                    is Beat.Ask -> {
                        hear(b.challenge.prompt)
                        hear(b.oops)
                        hear(b.yay)
                        hear(b.explain)
                        when (val c = b.challenge) {
                            is MemoryChallenge -> hear(c.remember)
                            is RecipeChallenge -> c.riddle?.let { hear(it) }
                            else -> Unit
                        }
                        val tries = r.nextInt(1, 4)
                        // One-try puzzles are sometimes failed, so the rescue and turning-back words are heard too.
                        if (b.oneTry && r.nextInt(3) == 0) Reply.Solved(1, 0, 1000, failed = true) else Reply.Solved(tries, tries - 1, 1000)
                    }
                    is Beat.Roll -> {
                        hear(b.why)
                        Reply.Rolled(r.nextBoolean(), r.nextInt(1, 3))
                    }
                    is Beat.Choose -> {
                        if (b.scene.battle == null) hearBook(a)
                        hear(b.prompt)
                        b.options.forEach { choices += it.said }
                        Reply.Picked(r.nextInt(b.options.size))
                    }
                    is Beat.Travel -> {
                        hearBook(a)
                        hear(b.prompt)
                        b.routes.forEach { hear(it.said) }
                        Reply.Picked(r.nextInt(b.routes.size))
                    }
                    is Beat.Shop -> {
                        hear(b.prompt)
                        if (b.stock.isNotEmpty() && r.nextInt(3) > 0) Reply.Bought(b.stock.random(r).itemId) else Reply.Next
                    }
                    is Beat.Night -> {
                        hear(b.lines)
                        Reply.Next
                    }
                    is Beat.Finale -> Reply.Next
                }
                a.reply(reply)
            }
            (a.beat as? Beat.Finale)?.let { hear(it.summary.lines) }
        }
        enumerateDomains(::hear)
        JourneyLines.numbered().forEach { hear(Speech.of(it)) }
        QuestBookLines.all().forEach { hear(Speech.of(it)) }
        Say.all(choices.toList()).forEach { hear(Speech.of(it)) }
        return sentences.sortedWith(compareBy({ it.who }, { it.text })).toCollection(linkedSetOf()) to sounds
    }
}

/**
 * Everything whose words depend on a small set of numbers, colors, letters or names, said once each, so no sentence of
 * them is left to the chance of a random adventure reaching it. Random play (above) still finds what depends on the story.
 */
private fun enumerateDomains(hear: (List<Speech>) -> Unit) {
    // Every sum a puzzle can make, in every costume that holds one.
    for (have in 1..9) for (more in 1..(10 - have)) for (missing in listOf(false, true)) {
        for (thing in Thing.entries) hear(Speech.of(addStory("", thing, have, more, missing)))
        hear(Speech.of(vaultStory(have, more, missing)))
    }
    // Everything the stories and people say, whether or not random play happened to reach it in this world.
    for (arc in Content.arcs) {
        val climax = when (val c = arc.climax) {
            is Climax.BossChoice -> listOfNotNull(c.ask, c.friendMeeting, c.friendEnd, c.rivalMeeting)
            is Climax.PuzzleScene -> emptyList()
            is Climax.Circuit -> listOf(c.ask) + c.endings.map { it.says }
        }
        val said = arc.setup + arc.returnSetup + listOf(arc.sealed, arc.keyFound, arc.gateOpens) + climax +
            arc.climaxSteps.flatMap { listOfNotNull(it.intro, it.yay, it.skipNote) } +
            arc.variants.flatMap { listOfNotNull(it.meeting, it.fightEnd, it.peaceEnd, it.afterword) } + arc.moments.map { it.says } +
            listOfNotNull(arc.opening?.ask, arc.missingGuests) + arc.opening?.options.orEmpty().map { it.says }
        said.forEach { hear(Speech.of(it)) }
    }
    for (npc in Content.npcs) {
        hear(Speech.of("<${npc.who.tag}>${npc.intro}"))
        for (n in npc.nodes) hear(Speech.of("<${npc.who.tag}>${n.says}"))
        // A friend in the party who helps with a puzzle.
        if (npc.helpsWith != null) {
            hear(Speech.of(JourneyLines(Random(1)).askFriend(npc.name)))
            hear(Speech.of("<${npc.who.tag}>${npc.helpLine ?: JourneyLines(Random(1)).friendHelps()}"))
        }
        npc.spareLine?.let { hear(Speech.of("<${npc.who.tag}>$it")) }
    }
    for (m in Content.monsters) for (t in listOf(m.taunt, m.beaten, m.wins)) hear(Speech.of(t))
    // Every puzzle module's questions and explanations.
    for (module in com.littledungeon.engine.rpg.learn.SkillModules.all.values) module.sentences().forEach { hear(Speech.of(it)) }
    // Every line that takes nothing in, every way it can be said: a rare variant is drawn by asking many times.
    fun everyPlainLine(from: Any) {
        for (method in from::class.java.declaredMethods) {
            if (method.parameterCount != 0 || method.returnType != String::class.java || method.isSynthetic) continue
            method.isAccessible = true
            repeat(60) { hear(Speech.of(method.invoke(from) as String)) }
        }
    }
    everyPlainLine(JourneyLines(Random(2)))
    everyPlainLine(RoomLines(Random(3)))
    // Lines that name a person, an item, a monster or a place, for every one of them.
    val lines = JourneyLines(Random(1))
    for (item in Content.items) repeat(30) {
        hear(Speech.of(lines.itemFound(item.name)))
        hear(Speech.of(lines.bought(item.name, 7)))
        hear(Speech.of(lines.foundGear(item.name)))
    }
    for (m in Content.monsters) repeat(30) {
        val lower = m.name.lowercase()
        for (line in listOf(lines.fightAsk(lower), lines.attackOops(m.name), lines.foeStunned(lower), lines.weaknessHit(lower), lines.befriended(lower), lines.victory(lower))) hear(Speech.of(line))
    }
    // A guardian remembered as a friend or a rival.
    for (g in Content.locations.mapNotNull { it.guardian }.distinct().mapNotNull { Content.monster(it) }) repeat(30) {
        hear(Speech.of(lines.guardianFriend(g.name)))
        hear(Speech.of(lines.guardianRival(g.name)))
    }
    for (l in Content.locations) repeat(30) {
        for (line in listOf(
            lines.arriveTown(l.name), lines.arriveWild(l.name), lines.hubAsk(l.name), lines.quiet(l.name), lines.dungeonAsk(l.name), lines.dungeonEnter(l.name),
            lines.alreadyDone(l.name), lines.dungeonDone(l.name), lines.thrownOut(l.name), lines.turnedBack(l.name), lines.backAway(l.name), lines.blockedRoad(l.name), lines.wakeUp(l.name),
        )) hear(Speech.of(line))
        for (terrain in Terrain.entries) for (danger in listOf(null, 0, 1, 2)) for (visited in listOf(false, true)) for (marked in listOf(false, true)) {
            hear(Speech.of(lines.routeSaid(l.name, terrain, danger, visited, marked)))
        }
    }
    for (npc in Content.npcs) repeat(30) { hear(Speech.of(lines.shopWelcome(npc.name))) }
    for (shop in Content.shops) repeat(30) { hear(Speech.of(lines.shopWelcome(shop.name))) }
    for (npc in Content.npcs.filter { it.passFlags.isNotEmpty() }) repeat(40) { hear(Speech.of(lines.tollBlocked(npc.name))) }
    val own = Content.npcs.flatMap { n -> n.nodes.flatMap { it.effects + it.options.flatMap { o -> o.effects } } }
        .plus(Content.arcs.flatMap { a -> a.moments.flatMap { it.effects } })
        .filterIsInstance<Effect.Puzzle>().mapNotNull { e -> e.skill?.let { Costume(it, e.ask.orEmpty(), e.thing ?: Thing.STONE) } }
    val costumes = Obstacle.entries.flatMap { costumesFor(it) } + own +
        Content.monsters.flatMap { m -> PICK_ONE_SKILLS.map { battleCostume(m, it) } }
    for (level in 1..5) {
        // A journey that has warmed up, with every skill at this level, so puzzles come at exactly this level.
        val j = Journey(level.toLong(), Hero(), SkillBook(levels = PICK_ONE_SKILLS.associateWith { level }), WorldMemory(), Clock { 0L })
        j.warmedUp.addAll(PICK_ONE_SKILLS)
        for (c in costumes) repeat(25) {
            val p = j.puzzleFor(c.skill, c.intro, c.thing)
            hear(p.prompt)
            hear(Coach.explain(p))
        }
        // The puzzles a boss sets on the peaceful way, in the boss's voice.
        for (arc in Content.arcs) {
            val who = arc.bossId?.let { Content.monster(it)?.who } ?: (arc.climax as? Climax.PuzzleScene)?.speaker?.let { Content.npc(it)?.who }
            for (step in arc.climaxSteps) repeat(60) { hear(j.peaceChallenge(step, who).prompt) }
            // A puzzle module's question goes on in the voice of whoever set it (the Ink Shadow's pictures in order): every one.
            if (level == 1) for (step in arc.climaxSteps) com.littledungeon.engine.rpg.learn.SkillModules[step.skill]?.let { m ->
                val tag = Regex("<([a-z]+)>").findAll(step.intro).lastOrNull()?.value.orEmpty()
                m.sentences().forEach { hear(Speech.of(tag + it)) }
            }
        }
        // The puzzle rooms of a dungeon, as the journey sets them up.
        for (seed in 1L..200L) {
            hear(ChallengeFactory.count(level, seed, Thing.STONE, "How many stones are on the bridge?").prompt)
            hear(ChallengeFactory.color(level, seed, "", speaker = Who.WIZARD).prompt)
            hear(ChallengeFactory.letter(level, seed, "").prompt)
            hear(ChallengeFactory.write(level, seed, "").prompt)
            hear(ChallengeFactory.write(level, seed, "", number = true).prompt)
            hear(ChallengeFactory.memory(level, seed).prompt)
            hear(ChallengeFactory.memory(level, seed).remember)
            hear(ChallengeFactory.sort(level, seed).prompt)
            hear(ChallengeFactory.skipCount(level, seed).prompt)
            hear(ChallengeFactory.puzzle(level, seed).prompt)
            hear(ChallengeFactory.pattern(level, seed).prompt)
        }
    }
}

fun main(args: Array<String>) {
    val (sentences, sounds) = VoiceCatalog.speech()
    val out = File(args.firstOrNull() ?: "lines.txt")
    out.parentFile?.mkdirs()
    // One recording per line: voice id, speaker, speed, pitch, then the sentence, separated by tabs.
    out.writeText(sentences.joinToString("\n", postfix = "\n") { "${Voice.voiceIdOf(it.text, it.who)}\t${it.who.sid}\t${it.who.speed}\t${it.who.pitch}\t${it.text}" })
    println("${sentences.size} sentences, ${sentences.sumOf { it.text.length }} characters -> $out")
    println("sound effects: ${sounds.joinToString(" ")}")
}


package com.littledungeon.engine.rpg

import com.littledungeon.engine.model.Speech
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.Reply
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import kotlin.random.Random
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

/**
 * The storyline's promises that tie the stories together (docs/design: the whole storyline): rivals count in the finale,
 * only friends come to the Ball, friends' homes light up, guardians remember the hero, and friends made earlier help later.
 */
class StoryBoardTest {
    private val bookOne = listOf("missing_pages", "dragon_peak", "thousand_lanterns", "quiet_river", "rubys_quest")
    private val bookTwo = listOf("goblin_king", "rascal_disguise", "great_race", "winter_market")

    private fun bookOneDone(flags: Set<String>) = WorldMemory(
        adventures = 5, pages = 5, book = "book_one", bookPages = 5, chaptersDone = bookOne.toSet(),
        arcsDone = bookOne.associateWith { 1 }, lastArc = "rubys_quest", flags = flags,
    )

    private fun bookTwoDone(flags: Set<String>) = WorldMemory(
        adventures = 10, pages = 10, book = "book_two", bookPages = 4, chaptersDone = bookTwo.toSet(), booksDone = setOf("book_one"),
        arcsDone = (bookOne + "ink_shadow" + bookTwo).associateWith { 1 }, lastArc = "winter_market", flags = flags,
    )

    /** Plays [storyId] to its end and returns every beat seen. */
    private fun play(storyId: String, world: WorldMemory, seed: Long = 3, peace: Boolean = true, setUp: (Journey) -> Unit = {}): Pair<Journey, List<Beat>> {
        val j = Journey(seed, Hero(), SkillBook(), world, Clock { 0L }, storyId = storyId)
        setUp(j)
        val r = Random(seed)
        val seen = mutableListOf<Beat>()
        var n = 0
        while (!j.finished && n++ < 5000) {
            seen += j.beat
            j.reply(Bots.answer(j, r, peace = peace))
        }
        assertTrue(j.finished, "$storyId plays to its end")
        return j to seen
    }

    private fun said(beats: List<Beat>): String = beats.flatMap { b ->
        when (b) {
            is Beat.Tell -> b.lines
            is Beat.Ask -> b.challenge.prompt
            is Beat.Choose -> b.prompt
            is Beat.Travel -> b.prompt
            else -> emptyList<Speech>()
        }
    }.filterIsInstance<Speech.Words>().joinToString(" ") { it.text }

    @Test
    fun `each rival of Book One leaves a Shadow cloud in the finale, and the finale is still won`() {
        val (j, beats) = play("ink_shadow", bookOneDone(setOf("rival:baron_grumblewick", "rival:big_dragon", "friend:bat_king", "friend:beaver_queen")))
        val words = said(beats)
        assertTrue("the Baron's sad ink" in words, "the Baron's cloud")
        assertTrue("the big dragon's sad smoke" in words, "the dragon's cloud")
        assertFalse("like scared little bats" in words, "no cloud for a friend")
        assertEquals(1, j.world.endings.size)
        val (_, friendly) = play("ink_shadow", bookOneDone(setOf("friend:baron_grumblewick", "friend:big_dragon", "friend:bat_king", "friend:beaver_queen")))
        assertFalse("Shadow cloud" in said(friendly), "no rivals, no clouds")
    }

    @Test
    fun `only friends come to the Storybook Ball, and the empty seats are noticed`() {
        val (_, beats) = play("ink_shadow", bookOneDone(setOf("rival:baron_grumblewick", "friend:big_dragon", "friend:bat_king", "friend:beaver_queen")))
        val ball = beats.filterIsInstance<Beat.Tell>().first { it.scene.place.id == "storybook_ball" }
        val guests = ball.scene.guests.map { it.id }
        assertTrue("big_dragon" in guests && "bat_king" in guests && "ruby" in guests && "professor_hoot" in guests, "$guests")
        assertFalse("baron_grumblewick" in guests, "a rival stays at home")
        assertTrue(ball.lines.filterIsInstance<Speech.Words>().any { "seats at the long table stay empty" in it.text })
    }

    @Test
    fun `every friend's home lights up on the map in the finale`() {
        val (_, beats) = play("ink_shadow", bookOneDone(setOf("friend:big_dragon")))
        val lit = beats.filterIsInstance<Beat.Travel>().first().lit
        assertTrue(setOf("mossbrook", "pennywhistle", "lantern_hollow", "fishers_dock", "castle_whisperwood", "lair_peak").all { it in lit }, "$lit")
        val (_, other) = play("missing_pages", WorldMemory())
        assertTrue(other.filterIsInstance<Beat.Travel>().all { it.lit.isEmpty() }, "only a finale lights the map")
    }

    @Test
    fun `Ruby's Quest asks whether to believe the knight, and Sir Dash remembers`() {
        val world = WorldMemory(
            adventures = 4, pages = 4, book = "book_one", bookPages = 4, chaptersDone = bookOne.take(4).toSet(), arcsDone = bookOne.take(4).associateWith { 1 },
        )
        val j = Journey(1, Hero(), SkillBook(), world, Clock { 0L }, storyId = "rubys_quest")
        var n = 0
        while (j.beat !is Beat.Choose && n++ < 50) j.reply(Reply.Next)
        val ask = j.beat as Beat.Choose
        assertEquals(listOf("Believe Sir Dash", "Go and find out"), ask.options.map { it.said })
        j.reply(Reply.Picked(0))
        assertTrue(j.holds(com.littledungeon.engine.rpg.story.Cond.Flag("run:believed_dash")))
    }

    @Test
    fun `a guardian made a friend hands over its key, and one that was beaten remembers`() {
        val (_, friendly) = play("dragon_peak", WorldMemory(adventures = 1, pages = 1, chaptersDone = setOf("missing_pages"), flags = setOf("friend:mossy_golem")))
        assertTrue(friendly.none { it.scene.battle?.foe?.id == "mossy_golem" }, "no fight with a friend")
        assertTrue("Mossy Golem" in said(friendly) && ("It is your friend now" in said(friendly) || "You made friends last time" in said(friendly)))
        val (j, rival) = play("dragon_peak", WorldMemory(adventures = 1, pages = 1, chaptersDone = setOf("missing_pages"), flags = setOf("rival:mossy_golem")))
        assertTrue("It remembers you" in said(rival) || "it has not forgotten you" in said(rival))
        assertFalse(j.world.flags.containsAll(listOf("friend:mossy_golem", "rival:mossy_golem")), "never both")
    }

    @Test
    fun `a friend in the party solves one of the last puzzles`() {
        val (_, beats) = play("ink_shadow", bookOneDone(setOf("friend:big_dragon"))) { it.party += "ruby" }
        assertTrue("I put every story in the castle in order" in said(beats), "Ruby puts one set of pictures in order")
    }

    @Test
    fun `Book Two friends live in the kingdom and help`() {
        val friends = setOf("friend:grubnik", "friend:masked_thief", "friend:winter_wolf", "friend:baron_grumblewick", "friend:beaver_queen")
        val world = bookTwoDone(friends)
        val j = Journey(2, Hero(), SkillBook(), world, Clock { 0L }, storyId = "lost_baby_dragon")
        assertTrue(j.holds(com.littledungeon.engine.rpg.content.Content.npc("king_grubnik")!!.presentWhen!!))
        assertTrue(j.holds(com.littledungeon.engine.rpg.content.Content.npc("great_moon_wolf")!!.presentWhen!!))
        assertTrue(j.holds(com.littledungeon.engine.rpg.content.Content.npc("rascal_fox")!!.presentWhen!!))
        // With the Moon Wolf along, the way is lit once in the story nobody points.
        val (_, beats) = play("lost_baby_dragon", world) { it.party += "great_moon_wolf" }
        assertTrue(beats.filterIsInstance<Beat.Travel>().count { t -> t.routes.any { it.marked } } == 1, "lit once")
        assertTrue("Follow the shining road" in said(beats))
        // While Rascal is the masked thief, he is not at his stall.
        val rascal = Journey(2, Hero(), SkillBook(), bookTwoDone(emptySet()), Clock { 0L }, storyId = "rascal_disguise")
        assertFalse(rascal.holds(com.littledungeon.engine.rpg.content.Content.npc("rascal_fox")!!.presentWhen!!))
    }

    @Test
    fun `the lost baby dragon is found past the snowy peak path, with the baker's cake for friends of Rascal`() {
        val (j, beats) = play("lost_baby_dragon", bookTwoDone(setOf("friend:masked_thief", "friend:grubnik")))
        assertTrue("dungeon:snowy_peak" in j.done, "the snowy path is climbed")
        assertTrue(beats.any { it is Beat.Ask && it.scene.place.id == "lair_peak_winter" })
        assertTrue(j.world.endings.single().startsWith("lost_baby_dragon_"))
    }
}

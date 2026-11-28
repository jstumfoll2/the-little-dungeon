package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.content.ContentPack
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Command
import com.littledungeon.engine.rpg.run.CommandCodec
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.PEACE_SKILLS
import com.littledungeon.engine.rpg.run.Reply
import com.littledungeon.engine.rpg.run.signature
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import kotlin.random.Random
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

/** The bugs found by the engine review of 2026-11-28 (B1, B2, B3, B6, B8), each held by a test. */
class ReviewFixesTest {
    private val later = WorldMemory(adventures = 1, pages = 1, lastArc = "missing_pages")

    /** A child who answers everything, follows the dragon's road, and fights (with [cookie], feeds a cookie when it can). */
    private fun answer(j: Journey, r: Random, cookie: Boolean): Reply = when (val b = j.beat) {
        is Beat.Choose -> {
            val c = b.options.indexOfFirst { it.icon == "item_friendship_cookie" }
            val fight = b.options.indexOfFirst { it.icon == "hub_fight" }
            when {
                cookie && c >= 0 -> Reply.Picked(c)
                fight >= 0 -> Reply.Picked(fight)
                else -> Reply.Picked(r.nextInt(b.options.size))
            }
        }
        is Beat.Travel -> Reply.Picked(b.routes.indexOfFirst { it.marked }.coerceAtLeast(0))
        is Beat.Ask -> Reply.Solved(1, 0, 1000)
        is Beat.Roll -> Reply.Rolled(false, 1)
        else -> Reply.Next
    }

    private fun playOut(j: Journey, seed: Long, cookie: Boolean, stopAfter: Int = 5000): Journey {
        val r = Random(seed)
        var n = 0
        while (!j.finished && n++ < stopAfter) j.reply(answer(j, r, cookie))
        return j
    }

    @Test
    fun `a boss won over with a cookie in the fight ends the story as a friend`() {
        var ended = 0
        for (seed in 1L..12L) {
            val j = playOut(Journey(seed, Hero().give("friendship_cookie", 5), SkillBook(), later, Clock { 0L }, storyId = "dragon_peak"), seed, cookie = true)
            if (!j.finished) continue
            ended++
            assertTrue("friend:big_dragon" in j.world.flags, "seed $seed: the dragon is a friend")
            assertFalse("rival:big_dragon" in j.world.flags, "seed $seed: and not also a rival")
            assertTrue(j.world.endings.all { it.endsWith("_peace") }, "seed $seed: the ending is the friendly one: ${j.world.endings}")
        }
        assertTrue(ended >= 10, "most journeys reach the end ($ended)")
    }

    @Test
    fun `a story brings home one page however it ends`() {
        for (cookie in listOf(false, true)) for (seed in 1L..6L) {
            val j = playOut(Journey(seed, Hero().give("friendship_cookie", if (cookie) 5 else 0), SkillBook(), later, Clock { 0L }, storyId = "dragon_peak"), seed, cookie)
            if (j.finished) assertEquals(1, j.hero.count("storybook_page"), "seed $seed, cookie $cookie")
        }
        assertTrue(Content.monsters.none { m -> m.drops.any { it.itemId == "storybook_page" } }, "pages come from endings, not from drops")
    }

    @Test
    fun `every peaceful puzzle is one a boss can set`() {
        for (arc in Content.arcs) for (step in arc.peaceSteps + arc.friendSteps) {
            assertTrue(step.skill in PEACE_SKILLS, "${arc.id}: ${step.skill}")
        }
    }

    @Test
    fun `monsters stop growing with the hero after a while`() {
        // Every level past the cap needs more stars; a hero this strong would otherwise meet a Baron of 200 health.
        val strong = Hero(xp = mapOf(com.littledungeon.engine.rpg.hero.Attribute.COURAGE to com.littledungeon.engine.rpg.hero.Progression.xpFor(15) + 1))
        assertTrue(strong.level >= 15)
        val j = Journey(3, strong, SkillBook(), WorldMemory(), Clock { 0L })
        val boss = Content.monster("baron_grumblewick")!!
        val f = com.littledungeon.engine.rpg.run.testFightHp(j, boss)
        assertTrue(f <= boss.hp * (100 + 12 * 7) / 100, "the Baron has $f health")
    }

    @Test
    fun `a tap keeps the beat it answered, written and read back`() {
        val c = Command(Reply.Picked(2, 1), 77, "Choose:camp:hub_fight,hub_peace")
        assertEquals(c, CommandCodec.decode(CommandCodec.encode(c)))
        assertEquals(Command(Reply.Next, 5), CommandCodec.decode("5|N"), "a log from before signatures still reads")
    }

    @Test
    fun `a saved adventure carries on in its own story when a newer build adds one`() {
        for (seed in listOf(42L, 7L, 1234L)) {
            val world = WorldMemory(adventures = 3, pages = 2, lastArc = "missing_pages")
            val j = Journey(seed, Hero(), SkillBook(), world, Clock { 0L })
            playOut(j, seed, cookie = false, stopAfter = 80)
            val extra = Content.arcs.last().copy(id = "a_new_story", title = "A New Story", minChapter = 1)
            val old = Content.packs
            Content.packs = old + object : ContentPack {
                override val id = "newer_build"
                override val arcs: List<Arc> = listOf(extra)
            }
            try {
                val again = Journey.replay(seed, Hero(), SkillBook(), world, j.commands, Clock { 0L }, storyId = j.arc.id, variantId = j.variant.id)
                assertEquals(j.arc.id, again.arc.id, "seed $seed: the same story")
                assertEquals(j.here, again.here, "seed $seed: in the same place")
                assertEquals(j.beat.signature(), again.beat.signature(), "seed $seed: at the same moment")
                assertTrue(again.replayedAll)
            } finally {
                Content.packs = old
            }
        }
    }

    @Test
    fun `a replay steps over a line the newer build added or took out`() {
        val seed = 5L
        val j = Journey(seed, Hero(), SkillBook(), WorldMemory(), Clock { 0L })
        playOut(j, seed, cookie = false, stopAfter = 60)
        val cmds = j.commands
        // Taken out: a line the child heard is gone from the newer build.
        val firstTell = cmds.indexOfFirst { it.beat!!.startsWith("Tell:") }
        val fewer = cmds.toMutableList().apply { add(firstTell, cmds[firstTell]) }
        val a = Journey.replay(seed, Hero(), SkillBook(), WorldMemory(), fewer, Clock { 0L }, storyId = j.arc.id, variantId = j.variant.id)
        assertEquals(j.beat.signature(), a.beat.signature(), "an extra heard line is stepped over")
        // Added: the newer build says something the saved adventure never heard.
        val more = cmds.toMutableList().apply { removeAt(firstTell) }
        val b = Journey.replay(seed, Hero(), SkillBook(), WorldMemory(), more, Clock { 0L }, storyId = j.arc.id, variantId = j.variant.id)
        assertEquals(j.beat.signature(), b.beat.signature(), "a new line is heard and the adventure goes on")
    }

    @Test
    fun `a replay that cannot follow stops where it parts, never answering the wrong question`() {
        val seed = 9L
        val j = Journey(seed, Hero(), SkillBook(), WorldMemory(), Clock { 0L })
        playOut(j, seed, cookie = false, stopAfter = 60)
        val firstChoice = j.commands.indexOfFirst { it.beat!!.startsWith("Choose:") || it.beat!!.startsWith("Travel:") }
        val broken = j.commands.toMutableList().apply { set(firstChoice, this[firstChoice].copy(beat = "Choose:nowhere:a,b")) }
        val a = Journey.replay(seed, Hero(), SkillBook(), WorldMemory(), broken, Clock { 0L }, storyId = j.arc.id, variantId = j.variant.id)
        assertFalse(a.replayedAll)
        assertEquals(firstChoice, a.commands.size, "kept every tap before the one that no longer fits")
    }
}

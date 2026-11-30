package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.JourneyState
import com.littledungeon.engine.rpg.run.atNight
import com.littledungeon.engine.rpg.run.fromNight
import com.littledungeon.engine.rpg.run.signature
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import kotlin.random.Random
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

/** Story Engine v2, step 8: a journey carried on from a saved night is the same journey as one replayed from the start. */
class NightsTest {
    private val world = WorldMemory(adventures = 2, pages = 2, lastArc = "missing_pages")

    @Test
    fun `a journey carried on from any night ends exactly as the one played`() {
        var nights = 0
        for (seed in 1L..16L) {
            val j = Journey(seed, Hero(), SkillBook(), world, Clock { 1000L })
            val r = Random(seed)
            val states = mutableListOf<JourneyState>()
            val signatures = mutableListOf<String>()
            var n = 0
            while (!j.finished && n++ < 5000) {
                j.atNight()?.let { states += it }
                signatures += j.beat.signature()
                j.reply(Bots.answer(j, r, peace = seed % 2 == 0L))
            }
            assertTrue(j.finished, "seed $seed")
            for (s in states) {
                nights++
                val all = j.commands
                val again = Journey.fromNight(seed, Hero(), SkillBook(), world, s, all.take(s.taps), all.drop(s.taps), Clock { 1000L }, j.arc.id, j.variant.id)!!
                assertTrue(again.finished && again.replayedAll, "seed $seed, night ${s.nightEnded}")
                assertEquals(j.commands, again.commands, "seed $seed: the same taps")
                assertEquals(j.world, again.world, "seed $seed: the same world")
                assertEquals(j.hero, again.hero, "seed $seed: the same hero")
                assertEquals(j.skills, again.skills, "seed $seed: the same skills")
                assertEquals(j.records, again.records, "seed $seed: the same puzzles")
            }
        }
        assertTrue(nights >= 8, "journeys camp for the night ($nights)")
    }

    @Test
    fun `a night that does not fit the taps is not used`() {
        val j = Journey(3, Hero(), SkillBook(), world, Clock { 0L })
        val r = Random(3)
        var state: JourneyState? = null
        while (!j.finished && state == null) {
            state = j.atNight()
            j.reply(Bots.answer(j, r))
        }
        val s = state ?: return
        assertNull(Journey.fromNight(3, Hero(), SkillBook(), world, s, j.commands.take(s.taps - 1), emptyList()))
        assertNull(Journey.fromNight(3, Hero(), SkillBook(), world, s.copy(here = "a_place_taken_out"), j.commands.take(s.taps), emptyList()))
    }

    @Test
    fun `an adventure saved before nights were kept has no night to carry on from`() {
        val j = Journey(5, Hero(), SkillBook(), world, Clock { 0L }, legacyStoryDraw = true)
        val r = Random(5)
        var n = 0
        while (!j.finished && n++ < 5000) {
            if (j.beat is Beat.Night) assertNull(j.atNight())
            j.reply(Bots.answer(j, r))
        }
    }
}

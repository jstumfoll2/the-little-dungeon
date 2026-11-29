package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.learn.ChallengeFactory
import com.littledungeon.engine.rpg.learn.Judging
import com.littledungeon.engine.rpg.learn.PotionKind
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

/** The hands-on puzzles' rules, judged in the engine (roadmap 2.8). */
class JudgingTest {
    @Test
    fun `memory doors open only in the order shown`() {
        val c = ChallengeFactory.memory(3, 7)
        for ((step, door) in c.sequence.withIndex()) {
            assertTrue(Judging.memoryRight(c, step, door))
            assertFalse(Judging.memoryRight(c, step, (door + 1) % c.doors.size).takeIf { c.doors.size > 1 } ?: false)
        }
        assertTrue(Judging.memoryDone(c, c.sequence.size))
    }

    @Test
    fun `a potion takes its ingredients in order when the order matters`() {
        for (seed in 1L..60L) {
            val c = ChallengeFactory.recipe(5, seed, PotionKind.GLOW)
            val added = mutableMapOf<com.littledungeon.engine.rpg.learn.Ingredient, Int>()
            while (true) {
                val next = Judging.recipeNext(c, added) ?: break
                assertTrue(Judging.recipeFits(c, added, next.ingredient))
                if (c.ordered) for (other in c.shelf) if (other != next.ingredient) assertFalse(Judging.recipeFits(c, added, other), "seed $seed")
                added[next.ingredient] = (added[next.ingredient] ?: 0) + 1
            }
            assertEquals(c.steps.sumOf { it.count }, added.values.sum())
        }
    }

    @Test
    fun `sorting, jigsaws and tracing`() {
        val c = ChallengeFactory.sort(3, 4)
        for (i in c.items.indices) {
            assertTrue(Judging.sortRight(c, i, c.home[i]))
            assertFalse(Judging.sortRight(c, i, (c.home[i] + 1) % c.baskets.size))
        }
        assertTrue(Judging.puzzleRight(2, 2)); assertFalse(Judging.puzzleRight(2, 3))
        val covered = listOf(false, false, false, false, false, false)
        assertTrue(Judging.traceReachable(covered, 0))
        assertFalse(Judging.traceReachable(covered, 4), "a stroke starts at its start")
        assertTrue(Judging.traceReachable(listOf(true, false, false, false, false, false), 3))
    }
}

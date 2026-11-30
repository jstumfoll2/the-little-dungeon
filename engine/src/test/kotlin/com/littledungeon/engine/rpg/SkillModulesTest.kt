package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.learn.Coach
import com.littledungeon.engine.rpg.learn.CoinsChallenge
import com.littledungeon.engine.rpg.learn.DirectionChallenge
import com.littledungeon.engine.rpg.learn.MoreFewerChallenge
import com.littledungeon.engine.rpg.learn.OddOneChallenge
import com.littledungeon.engine.rpg.learn.OrderChallenge
import com.littledungeon.engine.rpg.learn.OrdinalChallenge
import com.littledungeon.engine.rpg.learn.SkillModules
import com.littledungeon.engine.rpg.learn.StoryOrderChallenge
import com.littledungeon.engine.rpg.run.PEACE_SKILLS
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertTrue

/** Story Engine v2, step 10: puzzle modules make fair puzzles at every level, always with exactly one right answer. */
class SkillModulesTest {
    @Test
    fun `every module makes a fair puzzle at every level, the same for the same seed`() {
        for (m in SkillModules.all.values) for (level in 1..5) for (seed in 1L..300L) {
            val c = m.make(level, seed, "")
            assertEquals(m.skill, c.skill)
            assertEquals(c, m.make(level, seed, ""), "${m.skill} $level $seed")
            assertTrue(c.optionCount in 2..6, "${m.skill}: ${c.optionCount} options")
            assertTrue(c.answer in 0 until c.optionCount, "${m.skill} level $level seed $seed: $c")
            assertTrue(Coach.explain(c).isNotEmpty(), "${m.skill}: a miss is explained")
            when (c) {
                is DirectionChallenge -> assertEquals(c.goal, (c.hero.first + c.way.dx * kotlin.math.abs(c.goal.first - c.hero.first + c.goal.second - c.hero.second)) to (c.hero.second + c.way.dy * kotlin.math.abs(c.goal.first - c.hero.first + c.goal.second - c.hero.second)))
                is OrderChallenge -> assertEquals(1, c.options.count { it == c.next }, "$c")
                is OddOneChallenge -> assertEquals(1, c.items.count { it == c.items[c.odd] }, "$c")
                is OrdinalChallenge -> assertEquals(c.items.size, c.items.toSet().size)
                is MoreFewerChallenge -> assertEquals(c.piles.size, c.piles.toSet().size, "one pile is clearly the most: $c")
                is CoinsChallenge -> assertEquals(1, c.purses.count { it == c.price })
                else -> {}
            }
        }
    }

    @Test
    fun `a boss can set any module's puzzle, and every module's words are recorded`() {
        assertTrue(PEACE_SKILLS.containsAll(SkillModules.all.keys))
        val recorded = VoiceCatalog.domainSpeech().map { it.text }.toSet()
        for (m in SkillModules.all.values) for (s in m.sentences()) {
            for (p in com.littledungeon.engine.model.Voice.pieces(com.littledungeon.engine.model.Speech.of(s)).filterIsInstance<com.littledungeon.engine.model.Voice.Piece.Say>()) {
                assertTrue(p.text in recorded, "${m.skill}: ${p.text}")
            }
        }
    }

    @Test
    fun `a story told in picture cards asks for the card that really comes next`() {
        val steps = Content.arcs.flatMap { it.climaxSteps }.filter { it.pictures.isNotEmpty() }
        assertTrue(steps.size >= 7, "the tapestry, the Ink Shadow and the egg are told in cards")
        for (step in steps) for (level in 1..5) for (seed in 1L..100L) {
            val c = StoryOrderChallenge.make(level, seed, step.intro, step.pictures, step.shown)
            assertEquals(step.pictures[step.shown], c.options[c.answer])
            assertEquals(c.options.size, c.options.toSet().size, "$c")
            assertTrue(c.optionCount in 2..3)
            assertTrue(Coach.explain(c).isNotEmpty())
        }
    }
}

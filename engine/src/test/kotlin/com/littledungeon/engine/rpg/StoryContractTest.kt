package com.littledungeon.engine.rpg

import com.littledungeon.engine.model.Speech
import com.littledungeon.engine.model.Voice
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.isShown
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.Climax
import com.littledungeon.engine.rpg.story.Objective
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import kotlin.random.Random
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertNotNull
import kotlin.test.assertTrue

/**
 * What every story promises, whatever its shape, checked for every story in the game (Story Engine v2, step 8). A new
 * story is held to all of it the moment its pack is added.
 */
class StoryContractTest {
    private val world = WorldMemory(adventures = 1, pages = 1, lastArc = "none")

    /** Every way [arc] can end: the picture the child taps at the end (null: there is no choice) and how it is remembered. */
    private fun paths(arc: Arc): List<Pair<String?, String>> = when (val c = arc.climax) {
        is Climax.BossChoice -> listOf("hub_fight" to "fight", "hub_peace" to "peace")
        is Climax.PuzzleScene -> listOf(null to "done")
        is Climax.Circuit -> c.endings.map { it.icon to it.kind }
    }

    @Test
    fun `every story can be finished every way it can end, and keeps its promises on the way`() {
        for (arc in Content.arcs) for ((icon, kind) in paths(arc)) {
            var ended = 0
            for (seed in 1L..4L) {
                val j = Journey(seed, Hero(), SkillBook(), world, Clock { 0L }, storyId = arc.id)
                val r = Random(seed)
                var n = 0
                while (!j.finished && n++ < 4000) {
                    when (val b = j.beat) {
                        is Beat.Choose -> assertTrue(b.options.size <= 6, "${arc.id}: at most six pictures, not ${b.options.map { it.icon }}")
                        is Beat.Travel -> for (route in b.routes) assertTrue(j.isShown(j.kingdom.location(route.to)), "${arc.id}: a road to a hidden place")
                        else -> {}
                    }
                    j.reply(Bots.answer(j, r, peace = kind != "fight", prefer = icon))
                }
                if (!j.finished) continue
                ended++
                val where = "${arc.id} ($kind, seed $seed)"
                assertEquals(1, j.world.endings.size, where)
                assertTrue(j.world.endings.single().let { it.startsWith(arc.id + "_") && it.endsWith("_$kind") }, "$where: ${j.world.endings}")
                assertEquals(world.pages + 1, j.world.pages, "$where: exactly one page")
                assertEquals(1, j.hero.count("storybook_page"), "$where: one page in the bag")
                val friends = j.world.flags.filter { it.startsWith("friend:") }.map { it.removePrefix("friend:") }
                val rivals = j.world.flags.filter { it.startsWith("rival:") }.map { it.removePrefix("rival:") }
                assertTrue(friends.intersect(rivals.toSet()).isEmpty(), "$where: never both friend and rival")
                // A story with nobody to fight makes no boss a friend or a rival (a wolf pup on the road can still become a friend).
                // A dungeon's guardian is remembered too, as a friend or a rival, in any story.
                fun boss(id: String) = Content.monster(id)?.tier == com.littledungeon.engine.rpg.battle.Tier.BOSS
                if (arc.boss == null) assertTrue(rivals.none(::boss) && friends.none(::boss), "$where: nobody to befriend or beat")
                for (o in arc.objectives) if (o is Objective.Get) assertFalse(j.hero.has(o.itemId), "$where: ${o.itemId} goes back with the story")
            }
            assertTrue(ended >= 2, "${arc.id} can be finished as $kind ($ended of 4)")
        }
    }

    @Test
    fun `every place a story sends the hero can be reached`() {
        val k = Content.kingdom
        for (arc in Content.arcs) {
            val otherLairs = k.lairs.map { it.id }.toSet() - arc.lairId
            val places = arc.objectives.map {
                when (it) {
                    is Objective.Get -> it.from
                    is Objective.Reach -> it.placeId
                    is Objective.Talk -> it.at
                    is Objective.Clear -> it.dungeonId
                    is Objective.Gather -> it.parts.first().at
                }
            } + (arc.objectives.filterIsInstance<Objective.Gather>().flatMap { g -> g.parts.map { it.at } })
            for (p in places) {
                assertNotNull(k.locationOrNull(p), "${arc.id} names $p")
                assertNotNull(k.hops(k.camp.id, p, avoid = otherLairs), "${arc.id}: $p can be reached")
            }
            assertTrue(arc.objectives.last() == Objective.Reach(arc.lairId), "${arc.id}: the last goal is to reach the end")
            assertNotNull(Content.campaign.bookOf(arc.id), "${arc.id} belongs to a book")
        }
    }

    @Test
    fun `every line a story holds is recorded`() {
        val recorded = com.littledungeon.engine.rpg.VoiceCatalog.domainSpeech()
        for (arc in Content.arcs) {
            val climax = when (val c = arc.climax) {
                is Climax.BossChoice -> listOfNotNull(c.ask, c.friendMeeting, c.friendEnd, c.rivalMeeting)
                is Climax.PuzzleScene -> emptyList()
                is Climax.Circuit -> listOf(c.ask) + c.endings.map { it.says }
            }
            val lines = arc.setup + arc.returnSetup + listOf(arc.sealed, arc.keyFound, arc.gateOpens) + climax +
                arc.climaxSteps.flatMap { listOfNotNull(it.intro, it.yay, it.skipNote) } +
                arc.variants.flatMap { listOfNotNull(it.meeting, it.fightEnd, it.peaceEnd, it.afterword) } + arc.moments.map { it.says }
            for (line in lines.filter { it.isNotBlank() }) for (p in Voice.pieces(Speech.of(line)).filterIsInstance<Voice.Piece.Say>()) {
                assertTrue(p in recorded, "${arc.id}: not recorded: ${p.text}")
            }
        }
    }
}

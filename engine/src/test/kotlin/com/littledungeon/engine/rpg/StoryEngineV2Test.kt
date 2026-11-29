package com.littledungeon.engine.rpg

import com.littledungeon.engine.model.Who
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.content.ContentPack
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.run.Actor
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.Reply
import com.littledungeon.engine.rpg.run.shownLocations
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.Climax
import com.littledungeon.engine.rpg.story.Cond
import com.littledungeon.engine.rpg.story.DialogNode
import com.littledungeon.engine.rpg.story.Effect
import com.littledungeon.engine.rpg.story.Npc
import com.littledungeon.engine.rpg.story.Objective
import com.littledungeon.engine.rpg.story.Option
import com.littledungeon.engine.rpg.story.PeaceStep
import com.littledungeon.engine.rpg.story.Start
import com.littledungeon.engine.rpg.story.Variant
import com.littledungeon.engine.rpg.world.Location
import com.littledungeon.engine.rpg.world.LocationKind
import com.littledungeon.engine.rpg.world.Road
import com.littledungeon.engine.rpg.world.Terrain
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import kotlin.random.Random
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertFalse
import kotlin.test.assertTrue

/**
 * Story Engine v2, steps 2 to 6, in one test story: two objectives (talk to a friend, then reach a place that appears), a
 * friend who joins and helps, and a climax of puzzles with nobody to fight. This is the shape of Ruby's Quest.
 */
class StoryEngineV2Test {
    private val tower = Location("test_tower", "The Tall Tower", LocationKind.WILD, 0.1f, 0.4f, "A tall tower with one bright window.", residents = listOf("test_friend"))
    private val glade = Location(
        "test_glade", "The Hidden Glade", LocationKind.LAIR, 0.1f, 0.2f, "A glade nobody has ever found.",
        shownWhen = Cond.Flag("run:glade_found"),
    )
    private val friend = Npc(
        "test_friend", "Rosie", "A friend in a tower", Who.RUBY, "Rosie knows the way to the glade.", "Hello! I am Rosie.",
        listOf(Start("hello")),
        listOf(
            DialogNode(
                "hello", "I know the way to the Hidden Glade. Shall I come with you?",
                listOf(Option("Come with me", "talk_yes", "joined", listOf(Effect.Join("test_friend"), Effect.SetFlag("run:glade_found")))),
            ),
            DialogNode("joined", "Hooray! Let's go."),
        ),
        actor = Actor.RUBY,
        helpsWith = Skill.PATTERNS,
        helpLine = "I know patterns! That one is not it.",
    )
    private val story = Arc(
        id = "test_tapestry", title = "The Test Tapestry", lairId = "test_glade",
        objectives = listOf(Objective.Talk("test_friend", "test_tower"), Objective.Reach("test_glade")),
        climax = Climax.PuzzleScene(
            listOf(
                PeaceStep(Skill.PATTERNS, "<ruby>Which thread comes next?", "<ruby>Yes!"),
                PeaceStep(Skill.COLORS, "<ruby>Which color mends the hole?", "<ruby>The tapestry is whole!"),
            ),
            speaker = "test_friend",
        ),
        setup = listOf("A tapestry has come apart."),
        sealed = "There is nothing here yet.",
        gateOpens = "The glade opens.",
        variants = listOf(Variant("only", "The tapestry hangs in the glade, full of holes.", "", "Every thread is back.", afterword = "A drop of ink falls from nowhere.")),
    )
    private val pack = object : ContentPack {
        override val id = "test_v2"
        override val locations = listOf(tower, glade)
        override val roads = listOf(Road("camp", "test_tower", Terrain.ROAD, 0), Road("test_tower", "test_glade", Terrain.ROAD, 0))
        override val npcs = listOf(friend)
        override val arcs = listOf(story)
    }

    private fun <T> withPack(block: () -> T): T {
        val old = Content.packs
        Content.packs = old + pack
        return try { block() } finally { Content.packs = old }
    }

    @Test
    fun `a story with two goals, a friend who joins, a place that appears and no boss plays to the end`() = withPack {
        val j = Journey(9, Hero(), SkillBook(), WorldMemory(adventures = 1, pages = 1, lastArc = "missing_pages"), Clock { 0L }, storyId = "test_tapestry")
        assertFalse(glade in j.shownLocations, "the glade is hidden until Rosie shows the way")
        val r = Random(9)
        var sawRuby = false
        var afterword = false
        var n = 0
        while (!j.finished && n++ < 3000) {
            val b = j.beat
            if (Actor.RUBY in b.scene.cast) sawRuby = true
            if (b is Beat.Tell && "A drop of ink" in com.littledungeon.engine.model.Voice.caption(b.lines)) afterword = true
            if (b is Beat.Choose) assertTrue(b.options.size <= 6, "at most six pictures: ${b.options}")
            j.reply(Bots.answer(j, r))
        }
        assertTrue(j.finished, "the story ends")
        assertTrue("test_friend" in j.party, "Rosie came along")
        assertTrue(sawRuby, "and was drawn beside the hero")
        assertTrue(glade in j.shownLocations, "the glade appeared")
        assertTrue(afterword, "the afterword is told")
        assertEquals(setOf("test_tapestry_only_done"), j.world.endings)
        assertTrue(j.world.flags.none { it.startsWith("friend:") || it.startsWith("rival:") }, "nobody to befriend or beat: ${j.world.flags}")
        assertEquals(2, j.world.pages, "one page")
    }

    @Test
    fun `the dragon points to the first goal not done yet`() = withPack {
        val j = Journey(4, Hero(), SkillBook(), WorldMemory(adventures = 1, pages = 1, lastArc = "missing_pages"), Clock { 0L }, storyId = "test_tapestry")
        while (j.beat !is Beat.Travel) j.reply(Reply.Next)
        val t = j.beat as Beat.Travel
        assertEquals("test_tower", t.routes.single { it.marked }.to, "first, talk to Rosie")
        assertTrue(t.routes.none { it.to == "test_glade" }, "the glade is not on the map")
    }

    @Test
    fun `a friend in the party helps once with a puzzle of their kind`() = withPack {
        val j = Journey(4, Hero(), SkillBook(), WorldMemory(adventures = 1, pages = 1, lastArc = "missing_pages"), Clock { 0L }, storyId = "test_tapestry")
        j.party += "test_friend"
        val helper = com.littledungeon.engine.rpg.run.testPartyHelper(j, Skill.PATTERNS)
        assertEquals("test_friend", helper?.id)
        assertEquals(null, com.littledungeon.engine.rpg.run.testPartyHelper(j, Skill.LETTERS), "only with their own kind of puzzle")
    }
}

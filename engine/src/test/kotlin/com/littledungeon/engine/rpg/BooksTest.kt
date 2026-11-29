package com.littledungeon.engine.rpg

import com.littledungeon.engine.model.Voice
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.content.ContentPack
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.Reply
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.CoreBooks
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock
import kotlin.random.Random
import kotlin.test.Test
import kotlin.test.assertEquals
import kotlin.test.assertNull
import kotlin.test.assertTrue

/** Story Engine v2, step 1: the Storybook is read book by book, chapter by chapter, and ends each book with its finale. */
class BooksTest {
    private val campaign get() = Content.campaign
    private val four = setOf("missing_pages", "dragon_peak", "thousand_lanterns", "quiet_river")

    /** Stand-ins for Ruby's Quest and the Ink Shadow finale, until they are written: copies of a built story under their ids. */
    private fun <T> withLaterStories(block: () -> T): T {
        if (Content.arc("rubys_quest") != null && Content.arc("ink_shadow") != null) return block()
        val old = Content.packs
        val base = Content.arc("missing_pages")!!
        Content.packs = old + object : ContentPack {
            override val id = "later_stories"
            override val arcs: List<Arc> = listOf(base.copy(id = "rubys_quest", title = "Ruby's Quest"), base.copy(id = "ink_shadow", title = "The Ink Shadow"))
        }
        return try { block() } finally { Content.packs = old }
    }

    private fun picks(world: WorldMemory) = (1L..60L).map { Journey(it, Hero(), SkillBook(), world, Clock { 0L }).arc.id }.toSet()

    @Test
    fun `the first adventure opens book one at its first chapter`() {
        val j = Journey(1, Hero(), SkillBook(), WorldMemory(), Clock { 0L })
        assertEquals("missing_pages", j.arc.id)
        assertEquals("book_one", j.world.book)
        val first = Voice.caption((j.beat as Beat.Tell).lines)
        assertTrue(first.startsWith("Chapter one"), first)
        j.reply(Reply.Next)
        val second = Voice.caption((j.beat as Beat.Tell).lines)
        assertTrue(second.startsWith("Book one: The Fading Storybook"), second)
    }

    @Test
    fun `chapters open once the chapters they need are done`() {
        withLaterStories {
            val start = WorldMemory(adventures = 1, pages = 1, book = "book_one", bookPages = 1, chaptersDone = setOf("missing_pages"), lastArc = "missing_pages")
            assertEquals(setOf("dragon_peak", "thousand_lanterns", "quiet_river"), picks(start), "Ruby waits for the other chapters")
            val three = start.copy(adventures = 4, bookPages = 4, chaptersDone = four, lastArc = "quiet_river")
            assertTrue("rubys_quest" in picks(three), "Ruby's Quest opens after chapters one to four")
            assertTrue("ink_shadow" !in picks(three), "and the finale is not open yet")
            val all = three.copy(adventures = 5, bookPages = 5, chaptersDone = four + "rubys_quest", lastArc = "rubys_quest")
            assertEquals(setOf("ink_shadow"), picks(all), "with every chapter done, the finale is the only way on")
        }
    }

    @Test
    fun `after the finale the book is whole and book two begins`() {
        withLaterStories {
            val w = WorldMemory(adventures = 5, pages = 5, book = "book_one", bookPages = 5, chaptersDone = four + "rubys_quest")
            val ended = campaign.ended(w, "ink_shadow")
            assertTrue(ended.bookDone)
            assertEquals("book_one", ended.book.id)
            assertEquals("book_two", ended.world.book)
            assertEquals(setOf("book_one"), ended.world.booksDone)
            assertEquals(0, ended.world.bookPages)
            assertEquals(emptySet(), ended.world.chaptersDone)
            assertEquals(6, ended.world.pages, "the total keeps counting")
        }
    }

    @Test
    fun `a chapter never fills the page kept for the finale`() {
        var w = WorldMemory(adventures = 1, book = "book_one")
        repeat(10) { w = campaign.ended(w, "dragon_peak").world }
        assertEquals(5, w.bookPages)
        assertEquals(10, w.pages)
    }

    @Test
    fun `the finale played and won as a whole adventure celebrates the book`() {
        withLaterStories {
            val w = WorldMemory(adventures = 5, pages = 5, book = "book_one", bookPages = 5, chaptersDone = four + "rubys_quest", lastArc = "rubys_quest")
            for (seed in 1L..8L) {
                val j = Journey(seed, Hero(), SkillBook(), w, Clock { 0L })
                assertEquals("ink_shadow", j.arc.id)
                val said = StringBuilder()
                var n = 0
                val r = Random(seed)
                while (!j.finished && n++ < 5000) {
                    (j.beat as? Beat.Tell)?.let { said.append(Voice.caption(it.lines)).append(' ') }
                    j.reply(Bots.answer(j, r))
                }
                if (!j.finished) continue
                assertTrue("The Fading Storybook is whole again" in said, "seed $seed")
                assertTrue("A new book begins: The Hero's Own Story" in said, "seed $seed")
                assertEquals("book_two", j.world.book)
                return@withLaterStories
            }
            error("no journey reached the end")
        }
    }

    @Test
    fun `a world saved before books becomes book one and keeps its pages and friends`() {
        val old = WorldMemory(adventures = 7, pages = 7, arcsDone = mapOf("missing_pages" to 4, "dragon_peak" to 3), flags = setOf("friend:baron_grumblewick"), lastArc = "dragon_peak")
        val w = campaign.settle(old)
        assertEquals("book_one", w.book)
        assertEquals(setOf("missing_pages", "dragon_peak"), w.chaptersDone)
        assertEquals(2, w.bookPages, "the old book's two pages stay home")
        assertEquals(7, w.pages)
        assertEquals(old.flags, w.flags)
        val j = Journey(3, Hero(), SkillBook(), old, Clock { 0L })
        assertTrue(j.arc.id in setOf("thousand_lanterns", "quiet_river"), "the next chapter is one not played yet: ${j.arc.id}")
        assertEquals(3, campaign.chapter(old))
    }

    @Test
    fun `the books name each story once`() {
        val ids = CoreBooks.all.flatMap { it.arcIds }
        assertEquals(ids.size, ids.toSet().size)
        assertNull(campaign.after(CoreBooks.bookTwo))
        for (arc in Content.arcs) assertTrue(campaign.bookOf(arc.id) != null, "${arc.id} belongs to a book")
    }
}

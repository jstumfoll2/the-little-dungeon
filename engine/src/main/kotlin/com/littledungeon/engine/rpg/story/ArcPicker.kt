package com.littledungeon.engine.rpg.story

import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.world.WorldMemory
import kotlin.random.Random

/** Chooses which story to play next, and which chapter of its book it is. */
object ArcPicker {
    /** The chapter the next ending writes: 1 for a new book, rising by one for every page of the book won back. */
    fun chapter(world: WorldMemory, campaign: Campaign = Content.campaign): Int = campaign.chapter(world)

    /**
     * The first adventure is always the first chapter of the first book. After that: a chapter of the current book that is
     * open ([Campaign.open]), not the story played last time, the ones played least first, with a little shuffle. A story in
     * the game that no book names is open in every book.
     */
    fun pick(world: WorldMemory, random: Random, arcs: List<Arc> = Content.arcs, campaign: Campaign = Content.campaign): Arc {
        // One draw from the journey's dice, whatever the number of stories, so adding a story never changes anything else
        // a seed decides (a saved adventure replayed by a newer build rolls the same dice after this).
        val r = Random(random.nextLong())
        val byId = arcs.associateBy { it.id }
        if (world.adventures == 0) return byId[campaign.first.chapters.first().arcId] ?: arcs.first()
        val inBooks = campaign.books.flatMap { it.arcIds }.toSet()
        val loose = arcs.filter { it.id !in inBooks }
        val open = (campaign.open(world, byId.keys).mapNotNull { byId[it] } + loose).ifEmpty { arcs }
        val fresh = open.filter { it.id != world.lastArc }.ifEmpty { open }
        return fresh.minByOrNull { (world.arcsDone[it.id] ?: 0) * 10 + r.nextInt(10) }!!
    }

    /**
     * The pick as adventures saved before the story was kept in the save made it: one draw per story, straight from the
     * journey's dice, with the old five-page book and the three stories that waited for chapter two. Kept only so those saves
     * replay as they were played.
     */
    fun pickLegacy(world: WorldMemory, random: Random, arcs: List<Arc> = Content.arcs): Arc {
        // Only the stories that were in the game then: a story added since must not change the draw.
        val arcs = arcs.filter { it.id in LEGACY_ARCS }.ifEmpty { arcs }
        if (world.adventures == 0) return arcs.first()
        val chapter = world.pages % Campaign.LEGACY_PAGES + 1
        val open = arcs.filter { chapter >= 2 || it.id !in LEGACY_LATER }.ifEmpty { arcs }
        val fresh = open.filter { it.id != world.lastArc }.ifEmpty { open }
        return fresh.minByOrNull { (world.arcsDone[it.id] ?: 0) * 10 + random.nextInt(10) }!!
    }

    private val LEGACY_LATER = setOf("dragon_peak", "thousand_lanterns", "quiet_river")
    private val LEGACY_ARCS = listOf("missing_pages") + LEGACY_LATER
}

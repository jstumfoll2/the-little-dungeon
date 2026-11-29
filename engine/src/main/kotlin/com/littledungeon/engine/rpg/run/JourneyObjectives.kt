package com.littledungeon.engine.rpg.run

import com.littledungeon.engine.rpg.story.Objective
import com.littledungeon.engine.rpg.world.Location

// ------------------------------------------------------------- what the story asks for

/** Whether [o] is done in this adventure. */
internal fun Journey.isDone(o: Objective): Boolean = when (o) {
    is Objective.Get -> hero.has(o.itemId)
    is Objective.Reach -> o.placeId in visited
    is Objective.Talk -> "talked:${o.npcId}" in runFlags
    is Objective.Gather -> o.parts.count { hasFlag(it.flag) } >= o.n
    is Objective.Clear -> "dungeon:${o.dungeonId}" in done
}

/** The first objective not done yet, or null once there is nothing left but the end. */
internal fun Journey.nextObjective(): Objective? = arc.objectives.firstOrNull { !isDone(it) }

/** Where [o] is done: the place the baby dragon points to for it. */
internal fun Journey.placeOf(o: Objective): String = when (o) {
    is Objective.Get -> o.from
    is Objective.Reach -> o.placeId
    is Objective.Talk -> o.at
    is Objective.Gather -> (o.parts.firstOrNull { !hasFlag(it.flag) } ?: o.parts.first()).at
    is Objective.Clear -> o.dungeonId
}

/** Every objective before the last one (reaching the lair) is done, so the story can end. */
internal fun Journey.readyForClimax(): Boolean =
    arc.objectives.filterNot { it is Objective.Reach && it.placeId == arc.lairId }.all { isDone(it) }

/** Where the story wants the hero next: the place of the first objective not done yet, then the lair. */
internal fun Journey.goal(): Location {
    val next = arc.objectives.firstOrNull { !isDone(it) && !(it is Objective.Reach && it.placeId == arc.lairId) }
    return kingdom.location(next?.let { placeOf(it) } ?: arc.lairId)
}

/** The first thing to find (the key item), for the corner of the screen. */
internal val Journey.hasKey: Boolean
    get() = arc.objectives.filterIsInstance<Objective.Get>().firstOrNull()?.let { hero.has(it.itemId) } ?: false

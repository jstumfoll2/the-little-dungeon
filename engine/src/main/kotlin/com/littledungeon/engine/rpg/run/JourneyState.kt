package com.littledungeon.engine.rpg.run

import com.littledungeon.engine.model.Voice
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.content.Registry
import com.littledungeon.engine.rpg.hero.Attribute
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.learn.ChallengeRecord
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.world.RoomKind
import com.littledungeon.engine.rpg.world.WorldMemory
import com.littledungeon.engine.util.Clock

/**
 * Everything a journey is, in one place, at a night (the only moment it is taken: nothing is half done, and the next tap
 * starts a new day with fresh dice). With the journey's seed and start it carries the journey on from that night, so a
 * saved adventure replays only the taps of the day it was put down in. See [Journey.atNight] and [Journey.fromNight].
 */
data class JourneyState(
    val hero: Hero,
    val skills: SkillBook,
    val world: WorldMemory,
    val records: List<ChallengeRecord>,
    val party: List<String>,
    val stars: Map<Attribute, Int>,
    val here: String,
    val visited: Set<String>,
    val cameFrom: String,
    val hp: Int,
    val runFlags: Set<String>,
    val opened: Set<String>,
    val closed: Map<String, Int>,
    val moves: Int,
    val done: Set<String>,
    val dungeonRooms: Map<String, Int>,
    val walked: Set<String>,
    val dungeonPlans: Map<String, List<RoomKind>>,
    val monstersBeaten: Int,
    val faints: Int,
    val slips: Int,
    val warmedUp: Set<Skill>,
    val skillUse: Map<Skill, Int>,
    val sparkleLeft: Int,
    /** The day that is about to begin. */
    val day: Int,
    val dayEffort: Double,
    /** The time of the last tap. */
    val at: Long,
    /** What was said as night fell, and the day it ended. */
    val nightLine: String,
    val nightEnded: Int,
    /** How many taps led here: the save's taps after these are the ones to replay. */
    val taps: Int,
)

/** The journey as it stands, if it is at a night and can be carried on from here (see [JourneyState]). */
fun Journey.atNight(): JourneyState? {
    val b = beat as? Beat.Night ?: return null
    if (!nightly) return null
    return JourneyState(
        hero, skills, world, records.toList(), party.toList(), stars.toMap(), here, visited.toSet(), cameFrom, hp,
        runFlags.toSet(), opened.toSet(), closed.toMap(), moves, done.toSet(), dungeonRooms.toMap(), walked.toSet(),
        dungeonPlans.toMap(), monstersBeaten, faints, slips, warmedUp.toSet(), skillUse.toMap(), sparkleLeft, day, dayEffort,
        now, Voice.caption(b.lines), b.day, log.size,
    )
}

/** Puts this journey at the night [s] was taken at. [taps] are the taps that led there, kept as the journey's own. */
internal fun Journey.restore(s: JourneyState, taps: List<Command>) {
    hero = s.hero
    skills = s.skills
    world = s.world
    records.clear(); records += s.records
    party.clear(); party += s.party
    stars.clear(); stars += s.stars
    here = s.here
    visited.clear(); visited += s.visited
    cameFrom = s.cameFrom
    hp = s.hp
    runFlags.clear(); runFlags += s.runFlags
    opened.clear(); opened += s.opened
    closed.clear(); closed += s.closed
    moves = s.moves
    done.clear(); done += s.done
    dungeonRooms.clear(); dungeonRooms += s.dungeonRooms
    walked.clear(); walked += s.walked
    dungeonPlans.clear(); dungeonPlans += s.dungeonPlans
    monstersBeaten = s.monstersBeaten
    faints = s.faints
    slips = s.slips
    warmedUp.clear(); warmedUp += s.warmedUp
    skillUse.clear(); skillUse += s.skillUse
    sparkleLeft = s.sparkleLeft
    day = s.day
    dayEffort = s.dayEffort
    setNow(s.at)
    log.clear(); log += taps
    load(listOf(nightStep(s.nightLine, s.nightEnded)))
}

/**
 * The journey carried on from the night [state] was taken at, then through [after] (the taps since): the same as replaying
 * every tap from the start, without the days before. Null when [state] no longer fits this build's content (a place or
 * person it names is gone), and the caller replays from the start instead.
 */
fun Journey.Companion.fromNight(
    seed: Long, hero: Hero, skills: SkillBook, world: WorldMemory, state: JourneyState, before: List<Command>, after: List<Command>,
    clock: Clock = Clock.System, storyId: String? = null, variantId: String? = null, content: Registry = Content.registry,
): Journey? {
    if (before.size != state.taps) return null
    val j = Journey(seed, hero, skills, world, clock, storyId, variantId, legacyStoryDraw = false, content = content)
    if (j.kingdom.locationOrNull(state.here) == null || state.party.any { content.npc(it) == null }) return null
    if (state.visited.any { j.kingdom.locationOrNull(it) == null }) return null
    j.restore(state, before)
    j.replayFrom(after)
    return j
}

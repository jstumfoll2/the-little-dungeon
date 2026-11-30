package com.littledungeon.engine.rpg.story

import com.littledungeon.engine.rpg.learn.Skill

/** One way a story can turn out to be about: its own meeting at the end and its own endings. */
data class Variant(
    val id: String,
    /** Said at the lair, after the gate opens and before the choice. Tags choose speakers. */
    val meeting: String,
    /** The ending if the hero fought and won (a [Climax.BossChoice] only). */
    val fightEnd: String,
    /** The ending if the hero made peace, or the ending of a climax with nobody to fight. */
    val peaceEnd: String,
    /** Told after either ending: a sign of what is still to come (the Ink Shadow's trail through Book One). */
    val afterword: String? = null,
)

/**
 * One step on the peaceful way: a puzzle the boss sets (one of [PEACE_SKILLS]), and what is said before and after. When [skippedBy] is a flag the hero has
 * (something learned along the road), the boss says [skipNote] and goes straight to the next step: the hero already understands.
 */
data class PeaceStep(
    val skill: Skill,
    val intro: String,
    val yay: String,
    val skippedBy: String? = null,
    val skipNote: String? = null,
    /**
     * For an ordering step that tells this story's own events: its picture cards in the order they happened, of which the
     * first [shown] are laid out and the child picks the next. Without cards an ordering step is things growing in size.
     */
    val pictures: List<String> = emptyList(),
    val shown: Int = 0,
)

/**
 * Something the story shows when the hero first reaches a place: a clue, a sign, a letter. It can
 * need things to be true and can change things (a remembered fact, an item). This is how a story
 * leaves its mark on the world the hero is already walking through.
 */
data class Moment(val at: String, val says: String, val needs: List<Cond> = emptyList(), val effects: List<Effect> = emptyList())

/**
 * Something the hero must do before the story can end. The first one not done yet is where the baby dragon points, what the
 * quest book says next, and what the lair says is missing.
 */
sealed interface Objective {
    /** Bring home [itemId]; the dungeon [from] always gives it up when it is cleared. */
    data class Get(val itemId: String, val from: String) : Objective

    /** Go to [placeId]. */
    data class Reach(val placeId: String) : Objective

    /** Talk to [npcId], who is found at [at]. */
    data class Talk(val npcId: String, val at: String) : Objective

    /** Collect [n] of [parts]: each is a remembered fact that something at a place sets (a picture from a friend, a gift). */
    data class Gather(val parts: List<Part>, val n: Int = parts.size) : Objective

    /** Clear the dungeon [dungeonId] to its end. */
    data class Clear(val dungeonId: String) : Objective

    data class Part(val flag: String, val at: String)
}

/** How a story ends, once its objectives are done and the hero reaches the lair. */
sealed interface Climax {
    /**
     * The lair holds a boss, and the child chooses: fight, or make peace through [peaceSteps]. A boss made a friend in an
     * earlier adventure asks for help instead ([friendMeeting], [friendSteps], [friendEnd]); one who was beaten remembers it
     * ([rivalMeeting]).
     */
    data class BossChoice(
        val bossId: String,
        /** The question at the lair: how will you help? */
        val ask: String,
        val fightLabel: String,
        val peaceLabel: String,
        val peaceSteps: List<PeaceStep>,
        val friendMeeting: String? = null,
        val friendSteps: List<PeaceStep> = emptyList(),
        val friendEnd: String? = null,
        val rivalMeeting: String? = null,
        /** How the boss looks once it is a friend, when that is not how it looked before (the Ink Shadow becomes a paper sprite). */
        val friendArt: String? = null,
    ) : Climax

    /** Puzzles and then the ending, with nobody to fight (Ruby's tapestry). [speaker] is the person setting them, if any. */
    data class PuzzleScene(val steps: List<PeaceStep>, val speaker: String? = null) : Climax

    /**
     * A ring of [stops] to reach in order and no lair to open: at the last place, the child picks one of [endings] (the Great
     * Race: win the race, or stop to help a friend).
     */
    data class Circuit(val stops: List<String>, val ask: String, val endings: List<Ending>) : Climax {
        init {
            require(endings.size in 2..4) { "a circuit ends with a choice of two to four endings" }
        }
    }

    /** One way a [Circuit] can end: its picture and label, what is said, and how it is remembered ([kind], e.g. "done" or "peace"). */
    data class Ending(val icon: String, val label: String, val says: String, val kind: String)
}

/**
 * A choice at camp, after the setup: how the hero takes the news (Ruby's Quest: believe the knight, or go and find out).
 * Every option goes on to the same adventure; what was picked is remembered for the adventure ([OpeningOption.flag]).
 */
data class Opening(val ask: String, val options: List<OpeningOption>) {
    init {
        require(options.size in 2..4) { "an opening choice has two to four pictures" }
    }
}

data class OpeningOption(val icon: String, val label: String, val says: String, val flag: String? = null)

/**
 * A Shadow cloud in a finale: a quick puzzle set at the lair, before the climax, only while [needs] holds (a boss of an
 * earlier chapter was beaten instead of befriended). Rivals count, gently: every cloud is cleared whatever is answered.
 */
data class Cloud(val needs: Cond, val step: PeaceStep)

/**
 * Someone at the party after the ending ([Arc.afterwordAt]): a person or a monster made a friend, on screen while [needs]
 * holds (always, when null). [id] is a person's id or a monster's id.
 */
data class Guest(val id: String, val needs: Cond? = null, val art: String? = null)

/** A place that glows on the map while [needs] holds: a friend's home in a finale. */
data class Light(val placeId: String, val needs: Cond)

/** How the way to go is shown on the map. */
enum class Guide {
    /** The baby dragon points along the best road, and it glows. */
    PET,

    /** No road glows: the way is said as a direction to follow ("up and to the right"). */
    DIRECTIONS,
}

/**
 * A story to play through in one adventure: where it ends, what must be done to get there ([objectives]), how it ends
 * ([climax]), and what is said along the way. A story is data: add an Arc to a content pack to add a story. People, places
 * and items it names must exist in packs too. [variants] let one story be told several ways. Which book it belongs to, and
 * what must come first, is said by [Book].
 */
data class Arc(
    val id: String,
    val title: String,
    val lairId: String,
    /** The dungeon whose guardian holds the key item: the usual first objective. */
    val keyDungeonId: String? = null,
    val keyItemId: String? = null,
    /** How the story ends. */
    val climax: Climax,
    /** Told at camp before the adventure: what has happened, and how it ties into the Storybook. */
    val setup: List<String>,
    /** Said when the hero reaches the lair with an objective still to do. */
    val sealed: String,
    /** Said when the key item is found. */
    val keyFound: String = "",
    /** Said when the hero opens the way into the lair. */
    val gateOpens: String,
    val variants: List<Variant>,
    /** Clues and scenes along the way, shown the first time the hero reaches each place. */
    val moments: List<Moment> = emptyList(),
    /** Told at camp instead of [setup] once this story has been played before: shorter, and about what has changed. */
    val returnSetup: List<String> = emptyList(),
    /** The story so far in a sentence or two, for the quest book. */
    val summary: String = "",
    /** What the hero can find out along the way, for the quest book. */
    val clues: List<Clue> = emptyList(),
    /** Where the afterword is told, when it is somewhere else (the Storybook Ball, at the castle): a backdrop name. */
    val afterwordAt: String? = null,
    /** A choice at camp after the setup, if the story has one. */
    val opening: Opening? = null,
    /** Shadow clouds set at the lair before the climax, one for each that [Cloud.needs] (a finale counting rivals). */
    val clouds: List<Cloud> = emptyList(),
    /** Who comes to the party where the afterword is told ([afterwordAt]). Someone not here is not shown. */
    val guests: List<Guest> = emptyList(),
    /** Said at the party when a guest who comes as a friend (`friend:<id>`) stays at home, because they were beaten instead. */
    val missingGuests: String? = null,
    /** Places that glow on the map while this story is told: every friend's home, in a finale. */
    val lights: List<Light> = emptyList(),
    /** "winter" for a story told in the snow: winter backdrops where they are painted, and the snowy roads closed. */
    val season: String? = null,
    /** How the way is shown on the map: the baby dragon points ([Guide.PET]), or the way is only said aloud ([Guide.DIRECTIONS]). */
    val guide: Guide = Guide.PET,
    /** The baby dragon is lost in this story: it is not with the hero, and says nothing, until it is found at the lair. */
    val companionLost: Boolean = false,
    /** What must be done, in order. By default: get the key item from its dungeon (or reach each stop of a circuit), then reach the lair. */
    val objectives: List<Objective> = when (climax) {
        is Climax.Circuit -> climax.stops.map { Objective.Reach(it) }
        else -> listOfNotNull(keyItemId?.let { Objective.Get(it, requireNotNull(keyDungeonId) { "$id: a key item needs its dungeon" }) })
    } + Objective.Reach(lairId),
) {
    /** The boss, when the story ends with one. */
    val boss: Climax.BossChoice? get() = climax as? Climax.BossChoice

    /** The boss's id, or null for a story with nobody to fight. */
    val bossId: String? get() = boss?.bossId

    /** Every puzzle the climax can set. */
    val climaxSteps: List<PeaceStep>
        get() = when (val c = climax) {
            is Climax.BossChoice -> c.peaceSteps + c.friendSteps
            is Climax.PuzzleScene -> c.steps
            is Climax.Circuit -> emptyList()
        } + clouds.map { it.step }
}

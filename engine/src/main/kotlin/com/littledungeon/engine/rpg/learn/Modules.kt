package com.littledungeon.engine.rpg.learn

import com.littledungeon.engine.model.Speech
import kotlin.random.Random

/**
 * A kind of puzzle in one place: how it is made at each level, how a missed one is explained, and every sentence it can
 * say (for the voice catalog). The app draws each module's challenge with its own room. A story asks for a module's
 * puzzle by its [skill] (a boss's peaceful step, a person's puzzle); the dungeon rooms keep their own mix.
 */
interface SkillModule {
    val skill: Skill

    /** A puzzle at [level] (1 to 5), the same for the same [seed], said after [intro]. */
    fun make(level: Int, seed: Long, intro: String = ""): PickOne

    /** Why the right answer is right, said when the last try is missed. */
    fun explain(c: Challenge): List<Speech>

    /** Every sentence the module can say on its own, for the voice catalog. */
    fun sentences(): List<String> = buildList {
        for (level in 1..5) for (seed in 1L..120L) {
            val c = make(level, seed)
            addAll(c.prompt.texts())
            addAll(explain(c).texts())
        }
    }.distinct()
}

private fun List<Speech>.texts(): List<String> = filterIsInstance<Speech.Words>().map { it.text }

private fun ask(intro: String, question: String): List<Speech> = Speech.of(listOf(intro, question).filter { it.isNotBlank() }.joinToString(" "))

/** The skills added as modules, by skill. */
object SkillModules {
    val all: Map<Skill, SkillModule> = listOf(Directions, Ordering, SameDifferent, Ordinals, MoreFewer, Coins).associateBy { it.skill }

    operator fun get(skill: Skill): SkillModule? = all[skill]

    fun explain(c: Challenge): List<Speech> = all[c.skill]?.explain(c) ?: emptyList()
}

// ------------------------------------------------------------------ directions

enum class Way(val word: String, val dx: Int, val dy: Int) { UP("up", 0, -1), DOWN("down", 0, 1), LEFT("left", -1, 0), RIGHT("right", 1, 0) }

/** A little map: the hero in the middle of a [size] by [size] grid, the [goal] straight [way] from them. Which way? */
data class DirectionChallenge(
    override val level: Int,
    override val seed: Long,
    override val prompt: List<Speech>,
    val size: Int,
    val hero: Pair<Int, Int>,
    val goal: Pair<Int, Int>,
    val way: Way,
    val options: List<Way>,
) : PickOne {
    override val skill get() = Skill.DIRECTIONS
    override val optionCount get() = options.size
    override val answer get() = options.indexOf(way)
}

object Directions : SkillModule {
    override val skill = Skill.DIRECTIONS

    override fun make(level: Int, seed: Long, intro: String): DirectionChallenge {
        val r = Random(seed)
        val size = if (level <= 2) 3 else 5
        val mid = size / 2
        val way = Way.entries.random(r)
        val steps = if (level <= 3) 1 else r.nextInt(1, mid + 1)
        val goal = (mid + way.dx * steps) to (mid + way.dy * steps)
        // Level one: up or down against left or right. Later, all four.
        val options = if (level <= 1) {
            listOf(way, if (way.dx == 0) listOf(Way.LEFT, Way.RIGHT).random(r) else listOf(Way.UP, Way.DOWN).random(r)).shuffled(r)
        } else {
            Way.entries.shuffled(r)
        }
        return DirectionChallenge(level, seed, ask(intro, "Which way is the treasure? Tap the arrow."), size, mid to mid, goal, way, options)
    }

    override fun explain(c: Challenge): List<Speech> = (c as? DirectionChallenge)?.let { Speech.of("The treasure is ${it.way.word.uppercase()} from you. Follow the ${it.way.word} arrow!") } ?: emptyList()
}

// ------------------------------------------------------------------ ordering

/** Things in a row from smallest to biggest ([shown] sizes, 1 to 5), and the one that comes next. */
data class OrderChallenge(
    override val level: Int,
    override val seed: Long,
    override val prompt: List<Speech>,
    val thing: Thing,
    val shown: List<Int>,
    val next: Int,
    val options: List<Int>,
    /** Biggest first instead. */
    val shrinking: Boolean,
) : PickOne {
    override val skill get() = Skill.ORDERING
    override val optionCount get() = options.size
    override val answer get() = options.indexOf(next)
}

object Ordering : SkillModule {
    override val skill = Skill.ORDERING
    private val things = listOf(Thing.STONE, Thing.GEM, Thing.MUSHROOM, Thing.POTION, Thing.KEY)

    override fun make(level: Int, seed: Long, intro: String): OrderChallenge {
        val r = Random(seed)
        val thing = things.random(r)
        val shrinking = level >= 4 && r.nextBoolean()
        val length = if (level <= 2) 2 else 3
        val run = (1..5).toList().let { if (shrinking) it.reversed() else it }
        val start = r.nextInt(0, run.size - length)
        val shown = run.subList(start, start + length)
        val next = run[start + length]
        val count = if (level <= 1) 2 else 3
        val options = (listOf(next) + (1..5).filter { it != next && it !in shown }.shuffled(r).take(count - 1) + shown.shuffled(r))
            .distinct().take(count).shuffled(r)
        val word = if (shrinking) "biggest to smallest" else "smallest to biggest"
        return OrderChallenge(level, seed, ask(intro, "The ${thing.many} go from $word. Which one comes next?"), thing, shown, next, options, shrinking)
    }

    override fun explain(c: Challenge): List<Speech> = when (c) {
        is OrderChallenge -> Speech.of(if (c.shrinking) "Each one is a little SMALLER than the one before. This one comes next." else "Each one is a little BIGGER than the one before. This one comes next.")
        is StoryOrderChallenge -> Speech.of(if (c.shown == 0) "This is how the story begins. It comes first." else "This is what happened next in the story.")
        else -> emptyList()
    }
}

/**
 * A story told in picture cards ([cards], in the order things happened): the first [shown] are laid out in a row, and the
 * child picks the card that comes next. The cards are painted as items (`art_item_<card>`), so a story can tell its own
 * events in order: the Ink Shadow's life, the castle tapestry, the baby dragon's egg.
 */
data class StoryOrderChallenge(
    override val level: Int,
    override val seed: Long,
    override val prompt: List<Speech>,
    val cards: List<String>,
    val shown: Int,
    val options: List<String>,
) : PickOne {
    override val skill get() = Skill.ORDERING
    override val optionCount get() = options.size
    val next: String get() = cards[shown]
    override val answer get() = options.indexOf(next)

    companion object {
        /** Up to three cards to pick from: the next one, the ones still to come, then ones already laid out. */
        fun make(level: Int, seed: Long, intro: String, cards: List<String>, shown: Int): StoryOrderChallenge {
            require(cards.size >= 2 && shown in 0 until cards.size) { "a story in order needs a card to place: $cards, $shown" }
            val r = Random(seed)
            val later = cards.drop(shown + 1).shuffled(r)
            val before = cards.take(shown).shuffled(r)
            val options = (listOf(cards[shown]) + later + before).take(if (level <= 1) 2 else 3).shuffled(r)
            val question = if (shown == 0) "Which picture comes first?" else "Which picture comes next?"
            return StoryOrderChallenge(level, seed, ask(intro, question), cards, shown, options)
        }
    }
}

// ------------------------------------------------------------------ same and different

/** A row of things, all the same but one. */
data class OddOneChallenge(
    override val level: Int,
    override val seed: Long,
    override val prompt: List<Speech>,
    val items: List<Thing>,
    val odd: Int,
) : PickOne {
    override val skill get() = Skill.SAME_DIFFERENT
    override val optionCount get() = items.size
    override val answer get() = odd
}

object SameDifferent : SkillModule {
    override val skill = Skill.SAME_DIFFERENT

    override fun make(level: Int, seed: Long, intro: String): OddOneChallenge {
        val r = Random(seed)
        val (same, other) = Thing.entries.shuffled(r).take(2)
        val n = (2 + level).coerceAtMost(5)
        val odd = r.nextInt(n)
        val items = List(n) { if (it == odd) other else same }
        return OddOneChallenge(level, seed, ask(intro, "They all look the same, except one. Which one is different?"), items, odd)
    }

    override fun explain(c: Challenge): List<Speech> = (c as? OddOneChallenge)?.let {
        val same = it.items.first { t -> t != it.items[it.odd] }
        Speech.of("All the others are ${same.many}. This one is a ${it.items[it.odd].one}, so it is the different one.")
    } ?: emptyList()
}

// ------------------------------------------------------------------ first, second, third

/** A row of different things, counted from the left; which is in [position]? */
data class OrdinalChallenge(
    override val level: Int,
    override val seed: Long,
    override val prompt: List<Speech>,
    val items: List<Thing>,
    val position: Int,
) : PickOne {
    override val skill get() = Skill.ORDINALS
    override val optionCount get() = items.size
    override val answer get() = position - 1
}

object Ordinals : SkillModule {
    override val skill = Skill.ORDINALS
    val words = listOf("first", "second", "third", "fourth", "fifth")

    override fun make(level: Int, seed: Long, intro: String): OrdinalChallenge {
        val r = Random(seed)
        val n = (2 + level).coerceAtMost(5)
        val items = Thing.entries.shuffled(r).take(n)
        val position = r.nextInt(1, n + 1).coerceAtMost(if (level <= 2) 3 else 5)
        return OrdinalChallenge(level, seed, ask(intro, "Start at the arrow and count along. Which one is ${words[position - 1].uppercase()}?"), items, position)
    }

    override fun explain(c: Challenge): List<Speech> = (c as? OrdinalChallenge)?.let {
        Speech.of((1..it.position).joinToString(", ") { p -> words[p - 1].replaceFirstChar { ch -> ch.uppercase() } } + ". This one is ${words[it.position - 1]}.")
    } ?: emptyList()
}

// ------------------------------------------------------------------ more and fewer

/** Piles of a thing; which has the most (or, with [more] false, the fewest)? */
data class MoreFewerChallenge(
    override val level: Int,
    override val seed: Long,
    override val prompt: List<Speech>,
    val thing: Thing,
    val piles: List<Int>,
    val more: Boolean,
) : PickOne {
    override val skill get() = Skill.MORE_FEWER
    override val optionCount get() = piles.size
    override val answer get() = piles.indexOf(if (more) piles.max() else piles.min())
}

object MoreFewer : SkillModule {
    override val skill = Skill.MORE_FEWER
    private val things = listOf(Thing.STONE, Thing.COIN, Thing.GEM, Thing.MUSHROOM)

    override fun make(level: Int, seed: Long, intro: String): MoreFewerChallenge {
        val r = Random(seed)
        val thing = things.random(r)
        val more = level <= 2 || r.nextBoolean()
        val max = (3 + level * 2).coerceAtMost(10)
        val count = if (level <= 3) 2 else 3
        // Far apart at first, closer later: one apart only from level four.
        val gap = if (level <= 3) 3 else 1
        val piles = mutableListOf(r.nextInt(1, max - gap + 1))
        while (piles.size < count) {
            val n = r.nextInt(1, max + 1)
            if (piles.all { kotlin.math.abs(it - n) >= gap }) piles += n
        }
        val word = if (more) "MORE" else "FEWER"
        return MoreFewerChallenge(level, seed, ask(intro, "Which pile has $word ${thing.many}?"), thing, piles.shuffled(r), more)
    }

    override fun explain(c: Challenge): List<Speech> = (c as? MoreFewerChallenge)?.let {
        val n = if (it.more) it.piles.max() else it.piles.min()
        Speech.of("This pile has ${Words.number(n)} ${it.thing.words(n)}. That is the ${if (it.more) "most" else "fewest"}.")
    } ?: emptyList()
}

// ------------------------------------------------------------------ coins

/** Something costs [price] coins; which purse holds exactly that many? */
data class CoinsChallenge(
    override val level: Int,
    override val seed: Long,
    override val prompt: List<Speech>,
    val price: Int,
    val purses: List<Int>,
) : PickOne {
    override val skill get() = Skill.COINS
    override val optionCount get() = purses.size
    override val answer get() = purses.indexOf(price)
}

object Coins : SkillModule {
    override val skill = Skill.COINS

    override fun make(level: Int, seed: Long, intro: String): CoinsChallenge {
        val r = Random(seed)
        val max = (3 + level * 2).coerceAtMost(10)
        val price = r.nextInt(1, max + 1)
        val count = if (level <= 2) 2 else 3
        val others = (1..max).filter { it != price && (level >= 4 || kotlin.math.abs(it - price) >= 2) }.shuffled(r).take(count - 1)
        val purses = (others + price).shuffled(r)
        return CoinsChallenge(level, seed, ask(intro, "It costs ${Words.number(price).uppercase()} coins. Which purse has just the right coins?"), price, purses)
    }

    override fun explain(c: Challenge): List<Speech> = (c as? CoinsChallenge)?.let {
        val counted = (1..it.price).joinToString(" ") { n -> "${Words.capital(n)}!" }
        Speech.of("Let's count the coins. $counted Just right!")
    } ?: emptyList()
}

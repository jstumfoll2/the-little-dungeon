package com.littledungeon.engine.rpg.run

import com.littledungeon.engine.model.Speech
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.items.Item
import com.littledungeon.engine.rpg.learn.Words
import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.Objective
import com.littledungeon.engine.rpg.story.Quest

/**
 * One entry on the quest page. [giver] is the person whose picture it wears (null for the main story, which shows
 * [itemId], the thing the story needs). [title] is a few words for grown-ups reading along; the child hears [said].
 */
data class QuestEntry(
    val id: String,
    val title: String,
    val said: List<Speech>,
    val giver: String? = null,
    val itemId: String? = null,
    val done: Boolean = false,
)

/** One thing in the bag, or worn. Tapping it says [said]. */
data class BagEntry(val itemId: String, val name: String, val count: Int, val worn: Boolean, val said: List<Speech>)

/**
 * The quest book (issue #23): everything the hero carries, the story so far, the favors people asked for, and where to go
 * next. It is only read from the journey: opening it is not a [Command] and changes nothing, so a replay never sees it.
 * Everything in it is spoken, because the child can't read; [QuestBookLines] holds the words so the voice catalog can
 * list them all.
 */
data class QuestBook(
    val story: QuestEntry,
    val quests: List<QuestEntry>,
    /** Quests finished in this adventure. */
    val finished: List<QuestEntry>,
    val tip: List<Speech>,
    val bag: List<BagEntry>,
) {
    /** Read when the quest page opens: the story, every open quest, what was finished, and where to go next. */
    val questsSaid: List<Speech>
        get() = story.said + (if (quests.isEmpty()) Speech.of(QuestBookLines.noQuests()) else quests.flatMap { it.said }) +
            finished.flatMap { it.said } + tip

    /** Read when the bag page opens. */
    val bagSaid: List<Speech> get() = Speech.of(if (bag.isEmpty()) QuestBookLines.bagEmpty() else QuestBookLines.bagIntro())
}

/** The quest book as it stands now. */
fun Journey.questBook(): QuestBook {
    val story = QuestEntry(arc.id, arc.title, Speech.of(storySoFar().joinToString(" ")), itemId = (nextObjective() as? Objective.Get)?.itemId ?: arc.keyItemId)
    val open = Content.quests.filter { holds(it.starts) && !holds(it.done) }
    val finished = Content.quests.filter { it.id !in questsDoneBefore && holds(it.done) }
    return QuestBook(
        story,
        open.map { questEntry(it) },
        finished.map { q -> QuestEntry(q.id, q.title, Speech.of(QuestBookLines.finished(q)), giver = q.giver, done = true) },
        Speech.of(tip()),
        bagEntries(),
    )
}

/** The ids of quests already finished when this adventure began, so the book only cheers for new ones. */
internal fun Journey.questsDone(): Set<String> = Content.quests.filter { holds(it.done) }.map { it.id }.toSet()

private fun Journey.storySoFar(): List<String> = buildList {
    add(QuestBookLines.storyIs(arc.title))
    if (arc.summary.isNotBlank()) add(arc.summary)
    arc.clues.filter { hasFlag(it.flag) }.forEach { add(it.says) }
    val next = nextObjective()
    // A gathering says where the next missing part is.
    val said = if (next is Objective.Gather) next.copy(parts = listOf(next.parts.first { !hasFlag(it.flag) })) else next
    add(QuestBookLines.storyStep(arc, said, (next as? Objective.Gather)?.parts?.count { hasFlag(it.flag) } ?: 0))
}

/** An open quest at the step it is on, said only as far as the hero knows: a guess until they meet whom it names. */
private fun Journey.questEntry(q: Quest): QuestEntry {
    val step = q.steps.firstOrNull { !holds(it.until) } ?: q.steps.last()
    val guess = step.guess?.takeUnless { holds(step.knows) } ?: return QuestEntry(q.id, q.title, Speech.of(step.says), giver = q.giver)
    val secret = q.secret ?: return QuestEntry(q.id, q.title, Speech.of(guess), giver = q.giver)
    return QuestEntry(q.id, secret.title, Speech.of(guess), itemId = secret.itemId)
}

/** The baby dragon points the way: the next place down the road the story marks, toward where the story goes next. */
private fun Journey.tip(): String {
    val goal = goal()
    if (goal.id == here) return QuestBookLines.tipHere(goal.name)
    val road = markedRoad(roadsHere()) ?: return QuestBookLines.tipMap()
    val next = kingdom.location(road.other(here))
    return QuestBookLines.tip(next.name, goal.name)
}

private fun Journey.bagEntries(): List<BagEntry> {
    val worn = hero.worn.values.mapNotNull { Content.item(it) }.map { entry(it, 1, worn = true) }
    // In the order the content lists them, so the same things are always in the same places.
    val carried = Content.items.filter { hero.has(it.id) }.map { entry(it, hero.count(it.id), worn = false) }
    return worn + carried
}

private fun entry(item: Item, count: Int, worn: Boolean) = BagEntry(item.id, item.name, count, worn, Speech.of(QuestBookLines.item(item, count, worn)))

/** Every word of the quest book. Each takes only content and small numbers, so [all] can list every sentence. */
object QuestBookLines {
    fun storyIs(title: String) = "This is the story of $title."

    /** What the story asks for next ([next] is the first objective not done; [have] counts what is gathered so far). */
    fun storyStep(arc: Arc, next: Objective?, have: Int = 0): String = when (next) {
        is Objective.Get -> "We need the ${itemName(next.itemId)}. It is in ${place(next.from)}."
        is Objective.Talk -> "We need to talk to ${Content.npc(next.npcId)?.name ?: "someone"}, at ${place(next.at)}."
        is Objective.Gather -> "We have ${Words.number(have)} of ${Words.number(next.n)}. The next one is at ${place(next.parts.first().at)}."
        is Objective.Clear -> "We need to get all the way through ${place(next.dungeonId)}."
        is Objective.Reach -> if (next.placeId != arc.lairId) "Next we need to go to ${place(next.placeId)}." else toLair(arc)
        null -> toLair(arc)
    }

    private fun toLair(arc: Arc): String {
        val key = arc.objectives.filterIsInstance<Objective.Get>().firstOrNull()
        return if (key != null) "We have the ${itemName(key.itemId)}! Now we can go to ${place(arc.lairId)}." else "Now we can go to ${place(arc.lairId)}."
    }

    private fun itemName(id: String) = Content.item(id)?.name ?: "key"

    /** Every way [storyStep] can be said for [arc]. */
    fun storySteps(arc: Arc): List<String> = buildList {
        add(storyStep(arc, null))
        for (o in arc.objectives) when (o) {
            is Objective.Gather -> for (have in 0 until o.n) for (p in o.parts) add(storyStep(arc, o.copy(parts = listOf(p)), have))
            else -> add(storyStep(arc, o))
        }
    }

    fun noQuests() = "Nobody has asked us for help yet. Talk to the people in the towns!"

    fun finished(q: Quest) = "Quest done! ${q.doneSays}"

    fun tip(next: String, goal: String) =
        if (next == goal) "<pet>Let's go to ${lower(goal)} next!" else "<pet>Let's go to ${lower(next)} next. It is on the way to ${lower(goal)}."

    fun tipHere(goal: String) = "<pet>We made it to ${lower(goal)}!"

    fun tipMap() = "<pet>Let's look at the map and pick a road."

    fun bagIntro() = "Here is everything in your bag. Tap a picture to hear what it is."

    fun bagEmpty() = "Your bag is empty. Find treasure, or buy things in the shops!"

    fun item(item: Item, count: Int, worn: Boolean) = buildString {
        append(item.blurb)
        if (worn) append(" You are wearing it.")
        if (count > MAX_COUNT) append(" You have lots and lots.") else if (count > 1) append(" You have ${Words.number(count)}.")
    }

    /** Every sentence the quest book can say, for the voice catalog. */
    fun all(): List<String> = buildList {
        add(noQuests()); add(bagIntro()); add(bagEmpty()); add(tipMap())
        for (arc in Content.arcs) {
            add(storyIs(arc.title))
            add(arc.summary)
            arc.clues.forEach { add(it.says) }
            addAll(storySteps(arc))
        }
        for (q in Content.quests) {
            q.steps.forEach { add(it.says); it.guess?.let(::add) }
            add(finished(q))
        }
        val names = Content.locations.map { it.name }
        for (goal in names) {
            add(tipHere(goal))
            for (next in names) add(tip(next, goal))
        }
        for (item in Content.items) for (worn in listOf(false, true)) for (count in 1..MAX_COUNT + 1) add(item(item, count, worn))
    }.filter { it.isNotBlank() }

    /** The most of one thing said as a number; more is "lots and lots". */
    private const val MAX_COUNT = 99

    private fun place(id: String) = lower(Content.kingdom.location(id).name)

    /** "The Spider Caves" reads as "the Spider Caves" in the middle of a sentence. */
    private fun lower(name: String) = if (name.startsWith("The ")) "the " + name.removePrefix("The ") else name
}

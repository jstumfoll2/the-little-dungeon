package com.littledungeon.engine.rpg.learn

/**
 * The rules of the hands-on puzzles, kept out of the screens that draw them: whether a door, an ingredient, a basket, a
 * jigsaw slot or a traced dot is right. Pick-one puzzles are judged by [Coach.judge]. The screens only say where the
 * finger is; these say what that means, so the rules are tested here and every screen agrees.
 */
object Judging {
    /** Memory doors: the door to open at [step] of the sequence. */
    fun memoryRight(c: MemoryChallenge, step: Int, door: Int): Boolean = step in c.sequence.indices && c.sequence[step] == door

    fun memoryDone(c: MemoryChallenge, step: Int): Boolean = step >= c.sequence.size

    /** Potions: how many of a step are still to go in. */
    fun recipeLeft(step: RecipeStep, added: Map<Ingredient, Int>): Int = step.count - (added[step.ingredient] ?: 0)

    /** The next step not finished. */
    fun recipeNext(c: RecipeChallenge, added: Map<Ingredient, Int>): RecipeStep? = c.steps.firstOrNull { recipeLeft(it, added) > 0 }

    /** Whether [i] may go in now: the next step's ingredient when the order matters, otherwise any still needed. */
    fun recipeFits(c: RecipeChallenge, added: Map<Ingredient, Int>, i: Ingredient): Boolean =
        if (c.ordered) recipeNext(c, added)?.ingredient == i else c.steps.any { it.ingredient == i && recipeLeft(it, added) > 0 }

    /** Sorting: the basket [item] belongs in. */
    fun sortRight(c: SortChallenge, item: Int, basket: Int): Boolean = c.home.getOrNull(item) == basket

    /** Jigsaw: a piece goes in its own slot. */
    fun puzzleRight(piece: Int, slot: Int): Boolean = piece == slot

    /**
     * Tracing: dot [i] of a stroke can be covered once the stroke has begun near it (the first dot, or within three dots of
     * one already covered), so a finger can't fill in a stroke by jumping about.
     */
    fun traceReachable(covered: List<Boolean>, i: Int): Boolean =
        i == 0 || (maxOf(0, i - 3)..minOf(covered.size - 1, i + 3)).any { it != i && covered[it] }
}

package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.Reply
import com.littledungeon.engine.rpg.run.bestRoad
import com.littledungeon.engine.rpg.run.roadsHere
import kotlin.random.Random

/** Pretend children for tests that only need a journey played to its end. */
object Bots {
    /** Answers every puzzle, follows the dragon's road, makes peace when offered ([peace]) or fights, and picks at random otherwise. */
    fun answer(j: Journey, r: Random, peace: Boolean = true, prefer: String? = null): Reply = when (val b = j.beat) {
        is Beat.Choose -> {
            val want = b.options.indexOfFirst { it.icon == (prefer ?: if (peace) "hub_peace" else "hub_fight") }
            // A child set on fighting does not feed the boss a Friendship Cookie.
            val fair = b.options.indices.filter { peace || b.options[it].icon != "item_friendship_cookie" }.ifEmpty { b.options.indices.toList() }
            Reply.Picked(if (want >= 0) want else fair.random(r))
        }
        // With no road pointed out (a story where the way is only said), the child goes the way that was said.
        is Beat.Travel -> Reply.Picked(
            b.routes.indexOfFirst { it.marked && !it.blocked }.takeIf { it >= 0 }
                ?: j.bestRoad(j.roadsHere())?.let { best -> b.routes.indexOfFirst { it.to == best.other(b.here) && !it.blocked } }?.takeIf { it >= 0 }
                ?: b.routes.indices.first { !b.routes[it].blocked },
        )
        is Beat.Ask -> Reply.Solved(1, 0, 1000)
        is Beat.Roll -> Reply.Rolled(false, 1)
        else -> Reply.Next
    }

    /** Plays [j] to its end (or [limit] taps) and returns every beat seen. */
    fun play(j: Journey, seed: Long, peace: Boolean = true, limit: Int = 5000): List<Beat> {
        val r = Random(seed)
        val seen = mutableListOf<Beat>()
        var n = 0
        while (!j.finished && n++ < limit) {
            seen += j.beat
            j.reply(answer(j, r, peace))
        }
        return seen
    }
}

package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Journey
import com.littledungeon.engine.rpg.run.Reply
import kotlin.random.Random

/** Pretend children for tests that only need a journey played to its end. */
object Bots {
    /** Answers every puzzle, follows the dragon's road, makes peace when offered ([peace]) or fights, and picks at random otherwise. */
    fun answer(j: Journey, r: Random, peace: Boolean = true): Reply = when (val b = j.beat) {
        is Beat.Choose -> {
            val want = b.options.indexOfFirst { it.icon == if (peace) "hub_peace" else "hub_fight" }
            Reply.Picked(if (want >= 0) want else r.nextInt(b.options.size))
        }
        is Beat.Travel -> Reply.Picked(b.routes.indexOfFirst { it.marked && !it.blocked }.takeIf { it >= 0 } ?: b.routes.indices.first { !b.routes[it].blocked })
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

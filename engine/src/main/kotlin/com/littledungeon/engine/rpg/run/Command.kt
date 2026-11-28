package com.littledungeon.engine.rpg.run

/**
 * One thing the child did, and when. A journey is decided by its seed and the hero it starts with, so the
 * seed plus these commands, in order, rebuild it exactly (see [Journey.replay]). That is what lets the app
 * save after every tap and carry on after the phone was put down, closed or restarted.
 *
 * [at] is the clock's time of the tap: it is kept because "which skill was practiced longest ago" depends on it.
 *
 * [beat] is the [Beat.signature] of the beat it answered. When a saved adventure is replayed by a newer build of the game
 * (new stories, reworded lines), it shows where the newer build stops agreeing with what the child saw, so the replay
 * can step over what changed instead of quietly answering the wrong beat (see [Journey.replay]). Older logs have none.
 */
data class Command(val reply: Reply, val at: Long, val beat: String? = null)

/** One command as one line of text (`at|kind|fields`), for a log that is only ever added to. */
object CommandCodec {
    private const val SEP = '|'

    /** Between the time and the beat's signature in the first field (`at@signature`). A signature never holds it. */
    private const val MARK = '@'

    fun encode(c: Command): String {
        val head = if (c.beat == null) "${c.at}" else "${c.at}$MARK${c.beat}"
        return when (val r = c.reply) {
            Reply.Next -> "$head${SEP}N"
            is Reply.Solved -> "$head${SEP}S$SEP${r.tries}$SEP${r.hints}$SEP${r.millis}$SEP${if (r.failed) 1 else 0}$SEP${r.wrong.joinToString(",")}"
            is Reply.Bought -> "$head${SEP}B$SEP${r.itemId}"
            is Reply.Rolled -> "$head${SEP}R$SEP${if (r.usedReroll) 1 else 0}$SEP${r.sumTries}"
            is Reply.Picked -> "$head${SEP}P$SEP${r.index}$SEP${r.tries}"
        }
    }

    /** The command a line stands for, or null if it is not one (a half-written last line after the phone died, say). */
    fun decode(line: String): Command? = runCatching {
        val p = line.trim().split(SEP)
        val at = p[0].substringBefore(MARK).toLong()
        val beat = p[0].substringAfter(MARK, "").ifEmpty { null }
        val reply = when (p[1]) {
            "N" -> Reply.Next
            "S" -> Reply.Solved(p[2].toInt(), p[3].toInt(), p[4].toLong(), p[5] == "1", p[6].split(",").filter { it.isNotEmpty() }.map { it.toInt() })
            "B" -> Reply.Bought(p[2])
            "R" -> Reply.Rolled(p[2] == "1", p[3].toInt())
            "P" -> Reply.Picked(p[2].toInt(), p[3].toInt())
            else -> return null
        }
        Command(reply, at, beat)
    }.getOrNull()

    fun encodeAll(commands: List<Command>): String = commands.joinToString("") { encode(it) + "\n" }

    /** Every line that is a whole command, in order. A broken line ends the log: nothing after it can be trusted. */
    fun decodeAll(text: String): List<Command> {
        val out = mutableListOf<Command>()
        for (line in text.lineSequence()) {
            if (line.isBlank()) continue
            out += decode(line) ?: break
        }
        return out
    }
}

package com.littledungeon.feedback

import android.os.Build
import android.os.Debug
import android.os.SystemClock
import android.view.Choreographer
import com.littledungeon.engine.model.Voice
import com.littledungeon.engine.rpg.run.Beat

/**
 * What the game remembers so a grown-up's note can be pinned to the exact moment: the screen
 * showing now, the adventure's seed and every answer so far (an adventure can be replayed from
 * those: see [replayData]), and the last things said and done. Nothing leaves the phone until someone taps send.
 */
object FeedbackLog {
    private const val KEEP = 120
    private const val FRAMES = 600
    private const val HITCH = 100f
    private val events = ArrayDeque<String>()
    private val started = SystemClock.elapsedRealtime()

    /** The beat on screen, described for the report. */
    @Volatile
    var screen: String = "title screen"

    /** Seed, hero and skills of the adventure being played, and the replies given so far. */
    @Volatile
    var adventure: String = "no adventure yet"

    private val replies = mutableListOf<String>()

    /**
     * The adventure in progress as saved (its start and every tap): with it a developer can rebuild exactly what the
     * child saw (`Journey.replay`). Set by the game; empty when there is no adventure under way.
     */
    @Volatile
    var replayData: () -> String = { "" }

    // ------------------------------------------------------------ how smoothly the game runs (the performance pass)

    /** The time between the last [FRAMES] frames, in milliseconds, round and round. */
    private val frames = FloatArray(FRAMES)
    private var frameCount = 0
    private var watching = false

    /** Starts timing every frame (call on the main thread, once). A hitch of a tenth of a second or more is noted with the screen it happened on. */
    fun watchFrames() {
        // Robolectric (the screenshot tests) answers each frame request at once, so watching would never stop.
        if (watching || Build.FINGERPRINT == "robolectric") return
        watching = true
        Choreographer.getInstance().postFrameCallback(object : Choreographer.FrameCallback {
            private var last = 0L

            override fun doFrame(now: Long) {
                if (last != 0L) frame((now - last) / 1_000_000f)
                last = now
                Choreographer.getInstance().postFrameCallback(this)
            }
        })
    }

    @Synchronized
    private fun frame(ms: Float) {
        frames[frameCount % FRAMES] = ms
        frameCount++
        // A long gap is the app sleeping in the background, not a hitch.
        if (ms in HITCH..5_000f) note("hitch", "%.0f ms on %s".format(ms, screen))
    }

    /** Frame times over the last few seconds and the memory in use, for the report. */
    @Synchronized
    fun performance(): String {
        val n = minOf(frameCount, FRAMES)
        val recent = frames.copyOf(n).filter { it < 5_000f }
        val rt = Runtime.getRuntime()
        val mb = 1024f * 1024f
        val memory = "memory: %.0f of %.0f MB in use by the game, %.0f MB of pictures and sound".format(
            (rt.totalMemory() - rt.freeMemory()) / mb, rt.maxMemory() / mb, Debug.getNativeHeapAllocatedSize() / mb,
        )
        if (recent.isEmpty()) return "frames: not timed yet\n$memory"
        val sorted = recent.sorted()
        val avg = recent.average()
        return buildString {
            appendLine("frames: last %d, %.0f per second on average, slowest %.0f ms, 1 in 20 slower than %.0f ms, %d slower than a 30 per second frame".format(
                recent.size, 1000.0 / avg, sorted.last(), sorted[(sorted.size * 0.95).toInt().coerceAtMost(sorted.size - 1)], recent.count { it > 34f },
            ))
            append(memory)
        }
    }

    @Synchronized
    fun note(kind: String, text: String) {
        val t = (SystemClock.elapsedRealtime() - started) / 1000.0
        events += "+%.1fs %s: %s".format(t, kind, text.take(160))
        while (events.size > KEEP) events.removeFirst()
    }

    @Synchronized
    fun newAdventure(description: String) {
        adventure = description
        replies.clear()
        note("adventure", description)
    }

    @Synchronized
    fun reply(text: String) {
        replies += text
        note("reply", text)
    }

    @Synchronized
    private fun recent(n: Int): List<String> = events.toList().takeLast(n)

    @Synchronized
    private fun replyList(): String = replies.joinToString(", ").ifEmpty { "none yet" }

    /** The whole report, to share or paste. */
    fun report(note: String, tags: Collection<String>, version: String): String = buildString {
        appendLine("## Playtest note")
        appendLine(note.ifBlank { "(no words, just the moment below)" })
        if (tags.isNotEmpty()) appendLine("\nWhat kind: ${tags.joinToString(", ")}")
        appendLine("\n## Where it happened")
        appendLine(screen)
        appendLine("\n## Adventure (replayable)")
        appendLine(adventure)
        appendLine("Replies so far: ${replyList()}")
        replayData().takeIf { it.isNotBlank() }?.let {
            appendLine("\n## Replay data (journey.json, then journey.log: the adventure from its start)")
            appendLine(it)
        }
        appendLine("\n## Last things heard and done")
        recent(60).forEach { appendLine("- $it") }
        appendLine("\n## Phone")
        appendLine("App $version, ${Build.MANUFACTURER} ${Build.MODEL}, Android ${Build.VERSION.RELEASE}, ${Build.SUPPORTED_ABIS.firstOrNull()}")
        appendLine("\n## How smoothly it ran")
        appendLine(performance())
    }

    /** A short version that fits in a web address. */
    fun summary(note: String, tags: Collection<String>): String = buildString {
        appendLine(note.ifBlank { "(no words)" })
        if (tags.isNotEmpty()) appendLine("\nKind: ${tags.joinToString(", ")}")
        appendLine("\nWhere: $screen")
        appendLine("Adventure: $adventure")
        appendLine("\nLast:")
        recent(8).forEach { appendLine("- $it") }
        appendLine("\n(The full report is on the clipboard: paste it below.)")
    }

    /** What a beat looks like in the report. */
    fun describe(beat: Beat): String = when (beat) {
        is Beat.Tell -> "Story at ${beat.scene.place}, cast ${beat.scene.cast}: ${Voice.caption(beat.lines)}"
        is Beat.Found -> "Found ${beat.loot.kind} (${beat.loot.words}, color ${beat.loot.hue}): ${Voice.caption(beat.lines)}"
        is Beat.Ask -> "Challenge ${beat.challenge::class.simpleName} level ${beat.challenge.level} seed ${beat.challenge.seed} at ${beat.scene.place}: ${Voice.caption(beat.challenge.prompt)}"
        is Beat.Roll -> "Dice ${beat.dice}, reroll ${beat.reroll}, at ${beat.scene.place}: ${Voice.caption(beat.why)}"
        is Beat.Choose -> "Choice at ${beat.scene.place}: ${beat.options.map { it.said }}"
        is Beat.Travel -> "Map at ${beat.here}: ${beat.routes.map { "${it.name} (${it.terrain.word})" }}"
        is Beat.Shop -> "Shop ${beat.shopName}, ${beat.coins} coins: ${beat.stock.map { it.name }}"
        is Beat.Night -> "Night falls at the end of day ${beat.day}: ${Voice.caption(beat.lines)}"
        is Beat.Finale -> "Finale"
    }
}

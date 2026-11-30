package com.littledungeon

import android.graphics.Bitmap
import android.graphics.Canvas
import androidx.compose.ui.test.junit4.createAndroidComposeRule
import androidx.lifecycle.ViewModelProvider
import com.littledungeon.engine.rpg.run.Beat
import com.littledungeon.engine.rpg.run.Reply
import com.littledungeon.ui.game.GameViewModel
import com.littledungeon.ui.game.holdPages
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import org.robolectric.RobolectricTestRunner
import org.robolectric.annotation.Config
import org.robolectric.annotation.GraphicsMode
import java.io.File
import kotlin.random.Random

/**
 * Every kind of beat drawn by the real app, with the real pictures, on a 16:9 and a 20:9 phone (roadmap step 4.6): the
 * story, each kind of puzzle, choices, the map, dice, finds, shops, night and the finale. A screen that crashes fails the
 * build, and so does one that comes out blank. The pictures are saved in app/build/screenshots (kept with each CI run) so a
 * layout change can be looked at, beat by beat.
 */
@RunWith(RobolectricTestRunner::class)
@GraphicsMode(GraphicsMode.Mode.NATIVE)
abstract class ScreenshotTest(private val shape: String) {
    @get:Rule
    val compose = createAndroidComposeRule<MainActivity>()

    private val out = File("build/screenshots/$shape").apply { mkdirs() }

    @Test
    fun everyBeat() {
        println("[$shape] the app is up")
        compose.mainClock.autoAdvance = false
        holdPages = true
        val vm = ViewModelProvider(compose.activity)[GameViewModel::class.java]
        settle()
        shoot("title")
        val shot = mutableSetOf<String>()
        // A few adventures, so the beats one story doesn't have come up in another.
        repeat(ADVENTURES) {
            compose.runOnUiThread { vm.start() }
            println("[$shape] adventure ${it + 1}: ${vm.adventure?.arc?.id}")
            var steps = 0
            while (steps++ < MAX_STEPS) {
                val beat = vm.beat ?: break
                val kind = kind(beat)
                if (kind !in shot) {
                    settle()
                    shoot(kind)
                    shot += kind
                }
                val now = vm.beat ?: break
                if (now is Beat.Finale || vm.adventure?.finished == true) break
                compose.runOnUiThread { vm.reply(answer(now)) }
            }
            compose.runOnUiThread { vm.home() }
        }
        for (needed in listOf("Tell", "Choose", "Travel", "Ask", "Found", "Night", "Shop")) assertTrue("no $needed beat was drawn: $shot", shot.any { it.startsWith(needed) })
    }

    /** What makes a beat look different: its kind, and for a puzzle, which puzzle. */
    private fun kind(beat: Beat): String = when (beat) {
        is Beat.Ask -> "Ask-${beat.challenge::class.simpleName}"
        is Beat.Tell -> if (beat.scene.battle != null) "Tell-battle" else "Tell"
        else -> beat::class.simpleName ?: "Beat"
    }

    private val random = Random(7)

    /** A reply that keeps the story going, as a child who gets everything right would. */
    private fun answer(beat: Beat): Reply = when (beat) {
        is Beat.Ask -> Reply.Solved(1, 0, 2_000)
        // Choices and roads are picked at random, so a talk that always offers "ask again" first is left and the story goes on.
        is Beat.Choose -> Reply.Picked(random.nextInt(beat.options.size))
        is Beat.Travel -> Reply.Picked(beat.routes.indices.filter { !beat.routes[it].blocked }.randomOrNull(random) ?: 0)
        is Beat.Roll -> Reply.Rolled(false, 1)
        else -> Reply.Next
    }

    /** Lets the beat come on stage: its fade, the characters stepping in, the choices appearing. */
    private fun settle() {
        compose.mainClock.advanceTimeBy(SETTLE_MS)
        compose.waitForIdle()
    }

    private fun shoot(name: String) {
        println("[$shape] drawing $name")
        // The window drawn straight onto a picture: the test's own capture waits for a real frame, which a paused clock never gives.
        var drawn: Bitmap? = null
        compose.runOnUiThread {
            val window = compose.activity.window.decorView
            drawn = Bitmap.createBitmap(window.width.coerceAtLeast(1), window.height.coerceAtLeast(1), Bitmap.Config.ARGB_8888).also { window.draw(Canvas(it)) }
        }
        val picture = drawn!!
        File(out, "$name.png").outputStream().use { picture.compress(Bitmap.CompressFormat.PNG, 100, it) }
        assertFalse("$shape $name is blank", blank(picture))
    }

    /** True when every sampled pixel is the same colour: nothing was drawn. */
    private fun blank(b: Bitmap): Boolean {
        val first = b.getPixel(0, 0)
        for (y in 0 until b.height step 17) for (x in 0 until b.width step 17) if (b.getPixel(x, y) != first) return false
        return true
    }

    private companion object {
        const val ADVENTURES = 2
        const val MAX_STEPS = 1_500
        const val SETTLE_MS = 1_500L
    }
}

/** A common phone: 16 by 9. */
@Config(qualifiers = "w800dp-h450dp-land-mdpi", sdk = [35])
class Screenshot16by9Test : ScreenshotTest("16x9")

/** A tall modern phone: 20 by 9. */
@Config(qualifiers = "w1000dp-h450dp-land-mdpi", sdk = [35])
class Screenshot20by9Test : ScreenshotTest("20x9")

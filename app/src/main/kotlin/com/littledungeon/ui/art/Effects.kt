package com.littledungeon.ui.art

import androidx.annotation.DrawableRes
import androidx.compose.animation.core.EaseInOutSine
import androidx.compose.animation.core.FastOutSlowInEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.RepeatMode
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.res.painterResource

/** How a magic effect or a special item moves on screen. */
enum class Motion {
    /** Swells and glows softly (page glow, a quest item waiting to be picked up). */
    PULSE,

    /** Turns slowly (sparkle bursts, the snowflake charm). */
    SPIN,

    /** Drifts side to side and up and down (ink clouds, heart pops). */
    DRIFT,

    /** Bobs gently in place (items on show). */
    FLOAT,

    /** Slides down forever and loops without a seam (falling snow, confetti). */
    FALL,
}

/**
 * Draws a picture from art/src/saga_items.py (an `fx_` effect or an `item_` icon) and keeps it moving. Every motion
 * is a slow sine, so it never flickers, and FALL tiles the picture twice so the loop has no gap.
 */
@Composable
fun Effect(@DrawableRes id: Int, motion: Motion, modifier: Modifier = Modifier) {
    val t = rememberInfiniteTransition(label = "fx")
    val wave by t.animateFloat(0f, 1f, infiniteRepeatable(tween(1600, easing = EaseInOutSine), RepeatMode.Reverse), label = "wave")
    val turn by t.animateFloat(0f, 360f, infiniteRepeatable(tween(14000, easing = LinearEasing)), label = "turn")
    val slide by t.animateFloat(0f, 1f, infiniteRepeatable(tween(9000, easing = LinearEasing)), label = "slide")
    val sway by t.animateFloat(-1f, 1f, infiniteRepeatable(tween(2600, easing = FastOutSlowInEasing), RepeatMode.Reverse), label = "sway")
    val painter = painterResource(id)
    if (motion == Motion.FALL) {
        Box(modifier) {
            for (k in 0..1) {
                Image(
                    painter, contentDescription = null, contentScale = ContentScale.FillBounds,
                    modifier = Modifier.fillMaxSize().graphicsLayer {
                        translationY = (slide + k - 1f) * size.height
                        translationX = sway * size.width * 0.01f
                    },
                )
            }
        }
        return
    }
    Image(
        painter, contentDescription = null,
        modifier = modifier.graphicsLayer {
            when (motion) {
                Motion.PULSE -> { val s = 0.94f + wave * 0.1f; scaleX = s; scaleY = s; alpha = 0.75f + wave * 0.25f }
                Motion.SPIN -> { rotationZ = turn; val s = 0.97f + wave * 0.06f; scaleX = s; scaleY = s }
                Motion.DRIFT -> { translationX = sway * size.width * 0.06f; translationY = (wave - 0.5f) * size.height * 0.06f }
                Motion.FLOAT -> { translationY = (wave - 0.5f) * size.height * 0.05f; rotationZ = sway * 3f }
                Motion.FALL -> Unit
            }
        },
    )
}

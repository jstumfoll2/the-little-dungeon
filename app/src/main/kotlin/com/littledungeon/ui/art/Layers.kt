package com.littledungeon.ui.art

import android.content.res.Resources
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.util.LruCache
import androidx.annotation.DrawableRes
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.FilterQuality
import androidx.compose.ui.graphics.ImageBitmap
import androidx.compose.ui.graphics.asImageBitmap
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.IntSize
import kotlin.math.roundToInt

/**
 * A painted layer, cut down to the part of it that is drawn. Every layer of a character is painted on the character's whole
 * canvas (so they stack), and most of each is empty: the knight's 15 layers hold 48.6 MB of pixels, of which 2.5 MB are
 * drawn. [left], [top], [width] and [height] place [image] on the full canvas of [fullWidth] by [fullHeight].
 */
class CutPicture(
    val image: ImageBitmap?,
    val fullWidth: Int,
    val fullHeight: Int,
    val left: Int,
    val top: Int,
    val width: Int,
    val height: Int,
)

/**
 * Every layer the game has drawn, cut down and kept, shared by every screen, so a character coming back on stage is not
 * decoded again (that was a hitch at every scene change) and nothing is held twice. Bounded by bytes: an eighth of what the
 * app may use, which holds several full scenes.
 */
object Layers {
    /** Longest side, in pixels, worth keeping: a phone draws no layer bigger than this. */
    private const val MAX_SIDE = 1600

    private val cache = object : LruCache<Int, CutPicture>(((Runtime.getRuntime().maxMemory() / 8).coerceAtMost(Int.MAX_VALUE.toLong())).toInt()) {
        override fun sizeOf(key: Int, value: CutPicture): Int = (value.width * value.height * 4).coerceAtLeast(1)
    }

    fun get(resources: Resources, @DrawableRes id: Int): CutPicture {
        cache.get(id)?.let { return it }
        val layer = load(resources, id)
        cache.put(id, layer)
        return layer
    }

    /** Loads [ids] now (call off the main thread), so the characters of the next scene come on stage without a hitch. */
    fun warm(resources: Resources, ids: Collection<Int>) {
        ids.forEach { if (cache.get(it) == null) get(resources, it) }
    }

    private fun load(resources: Resources, @DrawableRes id: Int): CutPicture {
        // A picture painted bigger than any screen draws it (the rune door is 1800 by 2100) is read at half size.
        val bounds = BitmapFactory.Options().apply { inJustDecodeBounds = true; inScaled = false }
        BitmapFactory.decodeResource(resources, id, bounds)
        val sample = if (maxOf(bounds.outWidth, bounds.outHeight) > MAX_SIDE) 2 else 1
        val full = BitmapFactory.decodeResource(resources, id, BitmapFactory.Options().apply { inScaled = false; inSampleSize = sample })
            ?: return CutPicture(null, 1, 1, 0, 0, 0, 0)
        val w = full.width
        val h = full.height
        // The smallest box holding every pixel that is not fully see-through.
        var top = h
        var bottom = -1
        var left = w
        var right = -1
        val row = IntArray(w)
        for (y in 0 until h) {
            full.getPixels(row, 0, w, 0, y, w, 1)
            var first = -1
            var last = -1
            for (x in 0 until w) {
                if (row[x] ushr 24 != 0) {
                    if (first < 0) first = x
                    last = x
                }
            }
            if (first >= 0) {
                if (y < top) top = y
                bottom = y
                if (first < left) left = first
                if (last > right) right = last
            }
        }
        if (bottom < 0) {
            full.recycle()
            return CutPicture(null, w, h, 0, 0, 0, 0)
        }
        val cw = right - left + 1
        val ch = bottom - top + 1
        val cut: Bitmap = if (cw == w && ch == h) full else Bitmap.createBitmap(full, left, top, cw, ch).also { full.recycle() }
        return CutPicture(cut.asImageBitmap(), w, h, left, top, cw, ch)
    }
}

/** A layer drawn where it sits on its full canvas, which fills [modifier]. */
@Composable
fun CutLayer(@DrawableRes id: Int, modifier: Modifier = Modifier) {
    val resources = LocalContext.current.resources
    val layer = remember(id) { Layers.get(resources, id) }
    val image = layer.image ?: return
    Canvas(modifier.fillMaxSize()) {
        // Fitted and centred, as `Image` draws a whole picture (ContentScale.Fit), so a cut layer sits exactly where its
        // whole picture would.
        val scale = minOf(size.width / layer.fullWidth, size.height / layer.fullHeight)
        val x0 = (size.width - layer.fullWidth * scale) / 2f
        val y0 = (size.height - layer.fullHeight * scale) / 2f
        drawImage(
            image,
            dstOffset = IntOffset((x0 + layer.left * scale).roundToInt(), (y0 + layer.top * scale).roundToInt()),
            dstSize = IntSize((layer.width * scale).roundToInt().coerceAtLeast(1), (layer.height * scale).roundToInt().coerceAtLeast(1)),
            filterQuality = FilterQuality.Medium,
        )
    }
}

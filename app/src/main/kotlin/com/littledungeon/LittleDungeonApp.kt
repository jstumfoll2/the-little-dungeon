package com.littledungeon

import android.app.Application
import com.littledungeon.audio.Narrator
import com.littledungeon.audio.Sfx
import com.littledungeon.data.DragonName

/**
 * The narrator, the sound effects and the dragon's name live as long as the app, not the screen: a screen rebuilt by
 * Android (dark mode, the language, split screen) would otherwise reload the voice model and every recording's name.
 */
class LittleDungeonApp : Application() {
    val dragon: DragonName by lazy { DragonName(this) }
    val sfx: Sfx by lazy { Sfx(this) }
    val narrator: Narrator by lazy { Narrator(this) { dragon.name } }
}

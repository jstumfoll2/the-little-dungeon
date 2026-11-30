package com.littledungeon.engine.rpg.content

import com.littledungeon.engine.rpg.story.Arc
import com.littledungeon.engine.rpg.story.CoreArcs

/** Chapter one of Book One: Baron Grumblewick and the missing pages. */
object MissingPagesPack : ContentPack {
    override val id = "missing_pages"
    override val arcs: List<Arc> = listOf(CoreArcs.missingPages)
}

/** The dragon of Dragon's Peak, and Wren. */
object DragonPeakPack : ContentPack {
    override val id = "dragon_peak"
    override val arcs: List<Arc> = listOf(CoreArcs.dragonPeak)
}

/** The Night of a Thousand Lanterns: the Bat King, and Pip. */
object LanternsPack : ContentPack {
    override val id = "thousand_lanterns"
    override val arcs: List<Arc> = listOf(CoreArcs.thousandLanterns)
}

/** The River That Stopped Singing: the Beaver Queen, and Kit. */
object RiverPack : ContentPack {
    override val id = "quiet_river"
    override val arcs: List<Arc> = listOf(CoreArcs.quietRiver)
}

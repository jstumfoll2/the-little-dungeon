package com.littledungeon.engine.rpg

import com.littledungeon.engine.rpg.content.ArtAliases
import com.littledungeon.engine.rpg.content.Content
import com.littledungeon.engine.rpg.run.placeOf
import com.littledungeon.engine.rpg.story.Icons
import com.littledungeon.engine.rpg.world.RoomKind
import java.io.File
import kotlin.test.Test
import kotlin.test.assertTrue

/**
 * Every person, monster, item, place and icon the content mentions has its painted picture, so a
 * new content pack that forgets its art fails here and not on a child's screen.
 */
class ArtCoverageTest {
    private val res = listOfNotNull(System.getenv("ART_DIR"), "../app/src/main/res/drawable-nodpi", "app/src/main/res/drawable-nodpi").map { File(it) }.firstOrNull { it.isDirectory }

    private fun has(name: String) = File(res!!, "art_$name.webp").exists()

    private fun missing(names: Collection<String>) = names.filterNot { has(it) }

    private val faceLayers = listOf("body", "eye_open", "eye_closed", "mouth_calm", "mouth_talk")

    @Test
    fun peopleAndMonstersHaveTheirLayers() {
        if (res == null) return
        val art = (Content.npcs.map { it.art } + Content.monsters.map { it.art }).map { ArtAliases.resolve(it) }.distinct()
        val gone = missing(art.flatMap { a -> faceLayers.map { "${a}_$it" } })
        assertTrue(gone.isEmpty(), "missing character art: $gone")
    }

    @Test
    fun itemsHaveIconsAndGearHasOverlays() {
        if (res == null) return
        val gone = missing(Content.items.map { "item_${it.id}" })
        assertTrue(gone.isEmpty(), "missing item icons: $gone")
        val noOverlay = missing(Content.items.filter { it.isGear }.map { "gear_${it.id}" })
        assertTrue(noOverlay.isEmpty(), "missing gear overlays: $noOverlay")
    }

    @Test
    fun placesAndIconsHavePictures() {
        if (res == null) return
        val places = Content.locations.flatMap { listOfNotNull("scene_${it.theme}", it.winterTheme?.let { w -> "scene_$w" }) } + "scene_world_map_winter" + RoomKind.entries.map { "scene_${placeOf(it).id}" } +
            listOf("scene_world_map", "scene_camp")
        val gone = missing(places) + missing(Icons.all)
        assertTrue(gone.isEmpty(), "missing pictures: $gone")
    }

    @Test
    fun everyRigInTheManifestIsPainted() {
        if (res == null) return
        val people = (Content.npcs.map { it.art } + Content.monsters.map { it.art }).map { ArtAliases.resolve(it) }.distinct()
            .filter { a -> com.littledungeon.engine.rpg.art.ArtManifest.all.none { it.id == a } }
        val rigs = com.littledungeon.engine.rpg.art.ArtManifest.all + people.map { com.littledungeon.engine.rpg.art.ArtManifest.person(it) }
        val gone = rigs.flatMap { r -> r.painted.map { it.removePrefix("art_") } }.filterNot { has(it) }
        assertTrue(gone.isEmpty(), "missing layers: $gone")
    }

    /** The art drawn ahead of the planned stories (docs/design/new-story-art.md) is all there, with its faces. */
    @Test
    fun artForThePlannedStoriesIsPainted() {
        if (res == null) return
        val cast = listOf(
            "npc_nurse_maud", "npc_guard_tam", "npc_sir_dash", "npc_herald_pim", "npc_knitter_nan", "npc_tinker_dob",
            "npc_lady_plume", "npc_grubnik", "npc_snig", "npc_fox_cubs", "npc_ink_shadow", "npc_page_sprite",
            "monster_masked_thief", "monster_ink_shadow_big", "monster_grubnik", "npc_moon_wolf",
        ).map { ArtAliases.resolve(it) }
        val pictures = cast.flatMap { a -> faceLayers.map { "${a}_$it" } } +
            listOf("woolly_hat", "paper_crown", "snow_coat", "race_bib", "snow_boots").flatMap { listOf("gear_$it", "item_$it") } +
            listOf("scene_castle_whisperwood", "scene_undercroft", "scene_inkdeep", "scene_storybook_ball", "scene_goblin_throne",
                "scene_winter_market", "scene_frost_hollow", "scene_camp_winter", "fx_snowfall", "fx_ink_cloud", "item_letter_sign",
                "fx_crack") +
            listOf("tapestry_castle", "tapestry_dragon", "tapestry_crown", "tapestry_shadow", "story_blank", "story_lonely",
                "story_eating", "story_friend", "dragon_scale", "kit_shell", "please_page", "plume_feather", "dragon_bed",
                "story_egg_snow", "story_egg_hatch", "story_dragon_home").map { "item_$it" } +
            // Every story told in picture cards, as the stories tell it.
            Content.arcs.flatMap { it.climaxSteps }.flatMap { it.pictures }.map { "item_$it" }
        val gone = missing(pictures)
        assertTrue(gone.isEmpty(), "missing art for the planned stories: $gone")
        // Characters that float are told apart by their resolved art name.
        assertTrue(ArtAliases.hovers("npc_ink_shadow") && ArtAliases.hovers("npc_pip_bat") && !ArtAliases.hovers("npc_grubnik"))
    }
}

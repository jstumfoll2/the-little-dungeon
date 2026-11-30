package com.littledungeon.engine.rpg.content

/**
 * Characters that already have painted art under another name: a person who is also met as a foe,
 * or a monster that is one of the original cast. The app looks art up through [resolve].
 */
object ArtAliases {
    val names: Map<String, String> = mapOf(
        "monster_bandit_bess" to "npc_bandit_bess",
        "monster_ink_shadow" to "monster_ink_shadow_big",
        "monster_big_dragon" to "dragon_big",
        "npc_pip_bat" to "monster_bat",
        // Book Two friends who are first met as foes, and Princess Ruby, who has her own hero-sized painting.
        "npc_moon_wolf" to "monster_moon_wolf",
        "npc_great_moon_wolf" to "monster_moon_wolf",
        "npc_king_grubnik" to "npc_grubnik",
        "npc_rascal_disguised" to "monster_masked_thief",
        "npc_ruby" to "ruby",
        "npc_princess_ruby" to "ruby",
        "monster_grubnik" to "npc_grubnik",
        // Guardians and bosses of the new stories, painted as someone already drawn.
        "monster_ink_blot" to "npc_ink_shadow",
        "monster_scribble_beast" to "monster_inky_imp",
        "monster_sign_troll" to "monster_cave_troll",
        "monster_flour_ghost" to "monster_ghost",
        "monster_ice_crab" to "monster_rock_crab",
        "monster_frost_crab" to "monster_rock_crab",
        "monster_winter_wolf" to "monster_moon_wolf",
    )

    /** Characters that float instead of standing, so the app bobs them in the air (by their resolved art name). */
    private val floaters = setOf(
        "monster_ghost", "monster_bat", "monster_bat_king", "npc_fern_fairy", "npc_ink_shadow", "monster_ink_shadow_big",
        "npc_page_sprite", "shadow",
    )

    fun resolve(art: String): String = names[art] ?: art

    fun hovers(art: String): Boolean = resolve(art) in floaters
}

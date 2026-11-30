package com.littledungeon.engine.rpg.run

import com.littledungeon.engine.rpg.content.Content

/** Small hooks so tests can set up a moment (a shop open) without playing to it. */
internal fun Journey.testShop(shopId: String): List<JStep> =
    shop(Content.shop(shopId)!!, Content.npc(Content.shop(shopId)!!.keeper)) { emptyList() }

/** The rooms a dungeon deals for this journey (dealt on first ask, then kept). */
internal fun dealtRooms(j: Journey, dungeon: com.littledungeon.engine.rpg.world.Location): List<com.littledungeon.engine.rpg.world.RoomKind> = j.planOf(dungeon)

/** How many wrong answers sparkle magic can still take away this journey. */
internal fun Journey.sparklesLeft(): Int = sparkleLeft

/** The health a monster starts a fight with, for this hero (tests). */
internal fun testFightHp(j: Journey, m: com.littledungeon.engine.rpg.battle.Monster): Int = j.testScaled(m)

/** The friend in the party who would help with a puzzle of [skill] (tests). */
fun testPartyHelper(j: Journey, skill: com.littledungeon.engine.rpg.learn.Skill) = j.partyHelper(skill)

package com.littledungeon.engine.rpg.run

import com.littledungeon.engine.model.Speech
import com.littledungeon.engine.rpg.battle.Monster
import com.littledungeon.engine.rpg.battle.Tier
import com.littledungeon.engine.rpg.hero.Power
import com.littledungeon.engine.rpg.story.Guide
import com.littledungeon.engine.rpg.world.Location
import com.littledungeon.engine.rpg.world.LocationKind
import com.littledungeon.engine.rpg.world.Road
import com.littledungeon.engine.rpg.world.Terrain

/** The chance, on the first walk of a road with no monster on it, that something is found along the way. */
internal const val ROAD_EVENT_PERCENT = 30

/** The backdrop for a road. */
internal fun roadPlace(t: Terrain) = Place("road_${t.name.lowercase()}")

/** The roads out of where the hero is. Lairs that belong to other stories are not on this map. */
internal fun Journey.roadsHere(): List<Road> = kingdom.roadsFrom(here).filter { r ->
    val to = kingdom.location(r.other(here))
    isShown(r) && (to.kind != LocationKind.LAIR || to.id == arc.lairId)
}

/** Whether [l] is on the map now: a place that appears with the story is hidden until then. */
fun Journey.isShown(l: Location): Boolean = l.shownWhen?.let { holds(it) } ?: true

/** Whether [r] is on the map now: it and both its ends are shown. */
fun Journey.isShown(r: Road): Boolean =
    (r.shownWhen?.let { holds(it) } ?: true) && isShown(kingdom.location(r.a)) && isShown(kingdom.location(r.b))

/** The places on the map now, for the map screen. */
val Journey.shownLocations: List<Location> get() = kingdom.locations.filter { isShown(it) }

/** The roads on the map now, for the map screen. */
val Journey.shownRoads: List<Road> get() = kingdom.roads.filter { isShown(it) }

/** The road the baby dragon points at: the best road, when the story lets it point and it is here. */
internal fun Journey.markedRoad(roads: List<Road>): Road? = if (arc.guide == Guide.PET && petHere) bestRoad(roads) else null

/** The road that leads fastest toward [goal]. */
internal fun Journey.bestRoad(roads: List<Road>): Road? {
    val target = goal().id
    // Other stories' lairs and places not on the map yet are not a way through.
    val others = kingdom.lairs.map { it.id }.toSet() - arc.lairId + kingdom.locations.filter { !isShown(it) }.map { it.id }
    val hidden = kingdom.roads.filter { !isShown(it) }.map { it.id }.toSet()
    return roads.filter { !isClosed(it) }.minByOrNull { r ->
        val next = r.other(here)
        if (next == target) 0 else (kingdom.hops(next, target, avoid = others, blocked = hidden) ?: 99) + 1
    }
}

/** "Go up and to the right.": the way from [from] to [to] on the map, said in the words of the directions puzzle. */
internal fun Journey.wayTo(from: Location, to: Location): String {
    val up = when {
        to.y < from.y - WAY_SLACK -> "up"
        to.y > from.y + WAY_SLACK -> "down"
        else -> null
    }
    val side = when {
        to.x < from.x - WAY_SLACK -> "left"
        to.x > from.x + WAY_SLACK -> "right"
        else -> null
    }
    return say.wayIs(up, side)
}

/** How far apart two places must be on the map, across or down, before that way counts. */
private const val WAY_SLACK = 0.05f

internal fun Journey.travel(): List<JStep> {
    val roads = roadsHere()
    // Never leave the hero with every road closed: the ones closed for a while open again (a lair has only two roads).
    if (roads.isNotEmpty() && roads.all { isClosed(it) }) roads.forEach { closed.remove(it.id) }
    // A friend who knows the way (the Moon Wolf) lights the right road once, in a story where nobody points.
    val lighter = if (arc.guide == Guide.DIRECTIONS && markedRoad(roads) == null) partyHelper(com.littledungeon.engine.rpg.learn.Skill.DIRECTIONS)?.takeIf { it.spareLine != null } else null
    val lit = lighter?.let { bestRoad(roads) }
    if (lighter != null && lit != null) runFlags += "helped:${lighter.id}"
    val marked = markedRoad(roads) ?: lit
    val routes = roads.map { r ->
        val to = kingdom.location(r.other(here))
        val terrain = terrainOf(r)
        val blocked = isClosed(r)
        val danger = if (hero.seesDangers) r.danger.takeIf { terrain == r.terrain } ?: 0 else null
        Route(
            to.id, to.name, to.kind, terrain, danger, to.id in visited, r === marked, blocked,
            Speech.of(if (blocked) say.blockedRoad(to.name) else say.routeSaid(to.name, terrain, danger, to.id in visited, r === marked)),
        )
    }
    // With no road pointed out, the way is said: up or down, left or right, as the map shows it.
    val way = if (arc.guide == Guide.DIRECTIONS && lit == null) bestRoad(roads)?.let { wayTo(kingdom.location(here), kingdom.location(it.other(here))) } else null
    val prompt = Speech.of(listOfNotNull(say.travelPrompt(kingdom.location(here).name), way).joinToString(" ")) +
        (lighter?.takeIf { lit != null }?.let { Speech.of("<${it.who.tag}>${it.spareLine}") } ?: emptyList())
    val glowing = arc.lights.filter { holds(it.needs) && kingdom.locationOrNull(it.placeId) != null }.map { it.placeId }.toSet()
    return listOf(
        JStep(Beat.Travel(JourneyStory.mapScene(this), prompt, here, routes, glowing)) { reply ->
            val index = ((reply as? Reply.Picked)?.index ?: 0).coerceIn(routes.indices)
            // A closed road can't be taken; the first open one is taken instead.
            val road = roads[index].takeUnless { isClosed(it) } ?: roads.firstOrNull { !isClosed(it) } ?: roads[index]
            go(road)
        },
    )
}

/** Walks a road: what happens on the way, then arriving, unless something turns the hero back. */
internal fun Journey.go(road: Road): List<JStep> {
    moves++
    val from = here
    cameFrom = from
    val dest = kingdom.location(road.other(from))
    val terrain = terrainOf(road)
    val s = scene(roadPlace(terrain))
    val arrive = { arrive(dest) }
    val afterObstacle: () -> List<JStep> = {
        val chance = when {
            !road.terrain.monsters -> 0
            road.danger >= 2 -> 70
            else -> 50
        } / (if (hero.heroClass.power == Power.KEEN_EYES) 2 else 1) // a Ranger spots trouble early
        if (terrain.monsters && road.id !in opened && random.nextInt(100) < chance) {
            encounter(roadMonster(terrain, road.danger), s, retreat = { listOf(tell(scene(placeOf(kingdom.location(from))), say.backAway(kingdom.location(from).name))) }, onWin = arrive)
        } else if (walked.add(road.id) && random.nextInt(100) < ROAD_EVENT_PERCENT) {
            roadEvent(s).andThen(arrive)
        } else {
            arrive()
        }
    }
    val obstacle = terrain.obstacle
    return if (obstacle != null) {
        obstacle(obstacle, s, next = afterObstacle, turnBack = { turnedBack(road, from) })
    } else {
        afterObstacle()
    }
}

/** A road monster fitted to the road: little ones on easy roads, a chance of a tough one on dangerous ones. */
internal fun Journey.roadMonster(terrain: Terrain, danger: Int): Monster {
    val tier = if (danger >= 2 && random.nextInt(100) < 40) Tier.ELITE else Tier.MINION
    // Kinds the hero has made friends with (a cookie for a wolf pup) do not ambush them again.
    fun fair(m: Monster) = m.roams && m.tier == tier && !hasFlag("friend:${m.id}")
    val pool = content.monsters.filter { fair(it) && (it.habitat.isEmpty() || terrain in it.habitat) }
        .ifEmpty { content.monsters.filter { fair(it) } }
        .ifEmpty { content.monsters.filter { it.roams && it.tier == tier } }
    return pool.random(random)
}

internal fun Journey.turnedBack(road: Road, from: String): List<JStep> {
    closed[road.id] = moves + 3
    return listOf(tell(scene(placeOf(kingdom.location(from))), say.turnedBack(kingdom.location(from).name)))
}

/** Arriving somewhere: what the place does depends on what it is. */
internal fun Journey.arrive(l: Location): List<JStep> {
    here = l.id
    val first = visited.add(l.id)
    val story = if (first) moments(l) else emptyList()
    return story + when (l.kind) {
        LocationKind.CAMP, LocationKind.TOWN -> townHub(l, first)
        LocationKind.DUNGEON -> dungeon(l, first)
        LocationKind.WILD -> wild(l, first)
        LocationKind.LAIR -> lairArrival(l)
    }
}

/** What the story shows when the hero first reaches a place. */
internal fun Journey.moments(l: Location): List<JStep> {
    val s = sceneAt(l)
    return arc.moments.filter { it.at == l.id && holds(it.needs) }.flatMap { m ->
        listOf(tell(s, m.says)) + runEffects(m.effects, null, { emptyList() }, { emptyList() })
    }
}

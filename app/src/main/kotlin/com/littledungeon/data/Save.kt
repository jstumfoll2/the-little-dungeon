package com.littledungeon.data

import android.content.Context
import com.littledungeon.engine.rpg.hero.Attribute
import com.littledungeon.engine.rpg.hero.Hero
import com.littledungeon.engine.rpg.hero.HeroClass
import com.littledungeon.engine.rpg.items.Slot
import com.littledungeon.engine.rpg.run.Command
import com.littledungeon.engine.rpg.run.CommandCodec
import com.littledungeon.engine.rpg.run.JourneyState
import com.littledungeon.engine.rpg.world.RoomKind
import com.littledungeon.engine.rpg.learn.ChallengeRecord
import com.littledungeon.engine.rpg.learn.Skill
import com.littledungeon.engine.rpg.learn.SkillBook
import com.littledungeon.engine.rpg.world.WorldMemory
import org.json.JSONArray
import org.json.JSONObject
import java.io.File

/**
 * Everything the game keeps, stored only on this phone (no network permission exists).
 *
 * Between adventures: the hero, what they have learned and what the world remembers (`save.json`). During
 * one: where it started (`journey.json`: its seed and the starting state) and every tap since, one line each
 * (`journey.log`). The seed and the taps rebuild the adventure exactly, so a tap is saved the moment it is made
 * and nothing is lost if the phone is put down, or dies. The challenge log is one JSON object per line, ready
 * for a future on-device model to learn from; each puzzle is added the moment it is answered.
 */
class Save(context: Context) {
    private val file = File(context.filesDir, "save.json")
    private val log = File(context.filesDir, "challenges.jsonl")
    private val journeyFile = File(context.filesDir, "journey.json")
    private val commandFile = File(context.filesDir, "journey.log")
    private val nightFile = File(context.filesDir, "journey.night.json")

    data class State(val hero: Hero, val skills: SkillBook, val world: WorldMemory)

    /**
     * An adventure that was put down: its seed, the state it started from, what the child did in it, and the story it is
     * telling ([storyId], [variantId]), so a newer build of the game carries on the same story. Saves from before these
     * were kept have them null.
     */
    class Saved(val seed: Long, val start: State, val commands: List<Command>, val storyId: String? = null, val variantId: String? = null)

    fun load(): State = runCatching { stateFrom(JSONObject(file.readText())) }.getOrDefault(State(Hero(), SkillBook(), WorldMemory()))

    fun store(state: State) = write(file, stateJson(state))

    // ------------------------------------------------------------- the adventure in progress

    /** Starts keeping an adventure: its seed and where the hero stands as it begins. Any earlier one is gone. */
    fun begin(seed: Long, start: State, storyId: String, variantId: String) {
        end()
        write(journeyFile, stateJson(start).put("seed", seed).put("story", storyId).put("variant", variantId))
    }

    /** Replaces the taps kept with these: after a newer build of the game replayed the adventure and let some of them go. */
    fun rewrite(commands: List<Command>) {
        // A night kept from before no longer matches the taps.
        nightFile.delete()
        val tmp = File(commandFile.path + ".tmp")
        tmp.writeText(CommandCodec.encodeAll(commands))
        tmp.renameTo(commandFile)
    }

    /** Keeps one tap. A line cut short by the phone dying is ignored when the adventure is read back. */
    fun append(command: Command) {
        commandFile.appendText(CommandCodec.encode(command) + "\n")
    }

    /** Keeps the adventure as it stands at a night, so carrying on replays only the taps since (see `JourneyState`). */
    fun keepNight(s: JourneyState) = write(nightFile, night(s))

    /** The last night kept for the adventure in progress, if it can be read. */
    fun night(): JourneyState? = if (!nightFile.exists()) null else runCatching { night(JSONObject(nightFile.readText())) }.getOrNull()

    fun hasSaved(): Boolean = journeyFile.exists()

    fun saved(): Saved? {
        val json = runCatching { JSONObject(journeyFile.readText()) }.getOrNull() ?: return null
        return runCatching {
            val text = if (commandFile.exists()) commandFile.readText() else ""
            val commands = CommandCodec.decodeAll(text)
            // A line cut short by the phone dying is cut off the file, so the next tap starts a line of its own instead of
            // running on from the broken one (which would make every tap after it unreadable).
            val whole = CommandCodec.encodeAll(commands)
            if (whole != text) commandFile.writeText(whole)
            Saved(
                json.getLong("seed"), stateFrom(json), commands,
                json.optString("story").ifEmpty { null }, json.optString("variant").ifEmpty { null },
            )
        }.getOrNull()
    }

    /** The adventure in progress as it is saved, for a playtest note: with it the adventure can be replayed exactly. */
    fun replayText(): String =
        if (!journeyFile.exists()) "" else runCatching { journeyFile.readText() + "\n" + (if (commandFile.exists()) commandFile.readText() else "") }.getOrDefault("")

    /** The adventure is over (or let go): there is nothing to carry on from. */
    fun end() {
        journeyFile.delete()
        commandFile.delete()
        nightFile.delete()
    }

    /** Adds puzzles to the challenge log as they are answered. */
    fun logRecords(records: List<ChallengeRecord>) {
        if (records.isNotEmpty()) log.appendText(records.joinToString("") { record(it).toString() + "\n" })
    }

    // ------------------------------------------------------------- the whole state

    private fun stateJson(s: State) = JSONObject()
        .put("version", 1)
        .put("hero", hero(s.hero))
        .put("skills", skills(s.skills))
        .put("world", world(s.world))

    private fun stateFrom(json: JSONObject) = State(hero(json.getJSONObject("hero")), skills(json.getJSONObject("skills")), world(json.getJSONObject("world")))

    /** Written beside the file and moved into place, so a crash never leaves half a file. */
    private fun write(target: File, json: JSONObject) {
        val tmp = File(target.path + ".tmp")
        tmp.writeText(json.toString())
        tmp.renameTo(target)
    }

    // ------------------------------------------------------------- hero

    private fun hero(h: Hero) = JSONObject()
        .put("class", h.heroClass.name)
        .put("xp", JSONObject().also { o -> h.xp.forEach { (k, v) -> o.put(k.name, v) } })
        .put("coins", h.coins)
        .put("bag", JSONObject().also { o -> h.bag.forEach { (k, v) -> o.put(k, v) } })
        .put("worn", JSONObject().also { o -> h.worn.forEach { (k, v) -> o.put(k.name, v) } })

    private fun hero(o: JSONObject) = Hero(
        heroClass = enumOrNull<HeroClass>(o.optString("class")) ?: HeroClass.KNIGHT,
        xp = ints<Attribute>(o.optJSONObject("xp")),
        coins = o.optInt("coins"),
        bag = o.optJSONObject("bag")?.let { x -> x.keys().asSequence().associateWith { x.getInt(it) } } ?: emptyMap(),
        worn = o.optJSONObject("worn")?.let { x ->
            x.keys().asSequence().mapNotNull { k -> enumOrNull<Slot>(k)?.let { it to x.getString(k) } }.toMap()
        } ?: emptyMap(),
    )

    // ------------------------------------------------------------- skills

    private fun skills(s: SkillBook) = JSONObject()
        .put("levels", JSONObject().also { o -> s.levels.forEach { (k, v) -> o.put(k.name, v) } })
        .put("streaks", JSONObject().also { o -> s.streaks.forEach { (k, v) -> o.put(k.name, v) } })
        .put("last", JSONObject().also { o -> s.lastPracticed.forEach { (k, v) -> o.put(k.name, v) } })
        .put("recent", JSONObject().also { o -> s.recent.forEach { (k, v) -> o.put(k.name, v.joinToString("") { if (it) "1" else "0" }) } })
        .put("misses", JSONObject().also { o -> s.misses.forEach { (k, v) -> o.put(k.name, v) } })

    private fun skills(o: JSONObject) = SkillBook(
        levels = ints<Skill>(o.optJSONObject("levels")),
        streaks = ints<Skill>(o.optJSONObject("streaks")),
        lastPracticed = o.optJSONObject("last")?.let { x ->
            x.keys().asSequence().mapNotNull { k -> enumOrNull<Skill>(k)?.let { it to x.getLong(k) } }.toMap()
        } ?: emptyMap(),
        recent = o.optJSONObject("recent")?.let { x ->
            x.keys().asSequence().mapNotNull { k -> enumOrNull<Skill>(k)?.let { it to x.getString(k).map { c -> c == '1' } } }.toMap()
        } ?: emptyMap(),
        misses = ints<Skill>(o.optJSONObject("misses")),
    )

    // ------------------------------------------------------------- world

    private fun world(w: WorldMemory) = JSONObject()
        .put("adventures", w.adventures)
        .put("endings", JSONArray(w.endings.toList()))
        .put("flags", JSONArray(w.flags.toList()))
        .put("relations", JSONObject().also { o -> w.relations.forEach { (k, v) -> o.put(k, v) } })
        .put("pages", w.pages)
        .put("arcsDone", JSONObject().also { o -> w.arcsDone.forEach { (k, v) -> o.put(k, v) } })
        .put("lastArc", w.lastArc ?: "")
        .put("book", w.book ?: "")
        .put("bookPages", w.bookPages)
        .put("chaptersDone", JSONArray(w.chaptersDone.toList()))
        .put("booksDone", JSONArray(w.booksDone.toList()))

    private fun world(o: JSONObject) = WorldMemory(
        adventures = o.optInt("adventures"),
        endings = strings(o.optJSONArray("endings")).toSet(),
        flags = strings(o.optJSONArray("flags")).toSet(),
        relations = o.optJSONObject("relations")?.let { x -> x.keys().asSequence().associateWith { x.getInt(it) } } ?: emptyMap(),
        pages = o.optInt("pages"),
        arcsDone = o.optJSONObject("arcsDone")?.let { x -> x.keys().asSequence().associateWith { x.getInt(it) } } ?: emptyMap(),
        lastArc = o.optString("lastArc").ifEmpty { null },
        // A world saved before books has no "book": the engine's Campaign.settle turns it into Book One.
        book = o.optString("book").ifEmpty { null },
        bookPages = o.optInt("bookPages"),
        chaptersDone = strings(o.optJSONArray("chaptersDone")).toSet(),
        booksDone = strings(o.optJSONArray("booksDone")).toSet(),
    )

    // ------------------------------------------------------------- a night of the adventure in progress

    private fun night(s: JourneyState) = JSONObject()
        .put("hero", hero(s.hero)).put("skills", skills(s.skills)).put("world", world(s.world))
        .put("records", JSONArray(s.records.map { record(it) }))
        .put("party", JSONArray(s.party))
        .put("stars", JSONObject().also { o -> s.stars.forEach { (k, v) -> o.put(k.name, v) } })
        .put("here", s.here).put("visited", JSONArray(s.visited.toList())).put("cameFrom", s.cameFrom).put("hp", s.hp)
        .put("runFlags", JSONArray(s.runFlags.toList())).put("opened", JSONArray(s.opened.toList()))
        .put("closed", JSONObject().also { o -> s.closed.forEach { (k, v) -> o.put(k, v) } })
        .put("moves", s.moves).put("done", JSONArray(s.done.toList()))
        .put("dungeonRooms", JSONObject().also { o -> s.dungeonRooms.forEach { (k, v) -> o.put(k, v) } })
        .put("walked", JSONArray(s.walked.toList()))
        .put("dungeonPlans", JSONObject().also { o -> s.dungeonPlans.forEach { (k, v) -> o.put(k, JSONArray(v.map { it.name })) } })
        .put("monstersBeaten", s.monstersBeaten).put("faints", s.faints).put("slips", s.slips)
        .put("warmedUp", JSONArray(s.warmedUp.map { it.name }))
        .put("skillUse", JSONObject().also { o -> s.skillUse.forEach { (k, v) -> o.put(k.name, v) } })
        .put("sparkleLeft", s.sparkleLeft).put("day", s.day).put("dayEffort", s.dayEffort).put("at", s.at)
        .put("nightLine", s.nightLine).put("nightEnded", s.nightEnded).put("taps", s.taps)

    private fun night(o: JSONObject): JourneyState {
        fun intMap(x: JSONObject?) = x?.let { m -> m.keys().asSequence().associateWith { m.getInt(it) } } ?: emptyMap()
        val records = o.getJSONArray("records")
        return JourneyState(
            hero = hero(o.getJSONObject("hero")), skills = skills(o.getJSONObject("skills")), world = world(o.getJSONObject("world")),
            records = (0 until records.length()).map { record(records.getJSONObject(it)) },
            party = strings(o.optJSONArray("party")),
            stars = ints<Attribute>(o.optJSONObject("stars")),
            here = o.getString("here"), visited = strings(o.optJSONArray("visited")).toSet(), cameFrom = o.getString("cameFrom"), hp = o.getInt("hp"),
            runFlags = strings(o.optJSONArray("runFlags")).toSet(), opened = strings(o.optJSONArray("opened")).toSet(),
            closed = intMap(o.optJSONObject("closed")), moves = o.getInt("moves"), done = strings(o.optJSONArray("done")).toSet(),
            dungeonRooms = intMap(o.optJSONObject("dungeonRooms")), walked = strings(o.optJSONArray("walked")).toSet(),
            dungeonPlans = o.optJSONObject("dungeonPlans")?.let { m ->
                m.keys().asSequence().associateWith { k -> strings(m.getJSONArray(k)).map { RoomKind.valueOf(it) } }
            } ?: emptyMap(),
            monstersBeaten = o.getInt("monstersBeaten"), faints = o.getInt("faints"), slips = o.getInt("slips"),
            warmedUp = strings(o.optJSONArray("warmedUp")).map { Skill.valueOf(it) }.toSet(),
            skillUse = ints<Skill>(o.optJSONObject("skillUse")),
            sparkleLeft = o.getInt("sparkleLeft"), day = o.getInt("day"), dayEffort = o.getDouble("dayEffort"), at = o.getLong("at"),
            nightLine = o.getString("nightLine"), nightEnded = o.getInt("nightEnded"), taps = o.getInt("taps"),
        )
    }

    private fun record(o: JSONObject) = ChallengeRecord(
        Skill.valueOf(o.getString("skill")), o.getString("kind"), o.getInt("level"), o.getInt("tries"), o.getInt("hints"),
        o.getLong("millis"), o.getLong("at"), o.getLong("seed"), o.optBoolean("failed"),
    )

    private fun strings(a: JSONArray?): List<String> = a?.let { (0 until it.length()).map { i -> it.getString(i) } } ?: emptyList()

    private fun record(r: ChallengeRecord) = JSONObject()
        .put("skill", r.skill.name).put("kind", r.kind).put("level", r.level).put("tries", r.tries)
        .put("hints", r.hintsUsed).put("millis", r.millis).put("at", r.atMillis).put("seed", r.seed).put("failed", r.failed)

    private inline fun <reified E : Enum<E>> ints(o: JSONObject?): Map<E, Int> =
        o?.let { x -> x.keys().asSequence().mapNotNull { k -> enumOrNull<E>(k)?.let { it to x.getInt(k) } }.toMap() } ?: emptyMap()

    private inline fun <reified E : Enum<E>> enumOrNull(name: String): E? = enumValues<E>().firstOrNull { it.name == name }
}

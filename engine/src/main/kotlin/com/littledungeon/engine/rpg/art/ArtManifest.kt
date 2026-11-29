package com.littledungeon.engine.rpg.art

import com.littledungeon.engine.rpg.content.ArtAliases
import com.littledungeon.engine.rpg.items.Slot
import java.io.File

/**
 * How a painted layer moves. FACE is where the eyes and mouth are drawn. WING_MIRROR is the right-hand wing of a creature
 * seen from the front, which flaps opposite the left one. SHADOW stays on the ground while the rest hops or hovers.
 */
enum class Motion { STILL, BODY, HEAD, FACE, TAIL, WING, WING_MIRROR, ARM, SHADOW }

/** A point on a character's canvas, 0 to 1 across and down: where a part turns. */
data class Pivot(val x: Float, val y: Float)

/**
 * One layer of a character, painted as `art_<rig>_<name>`. A layer with [unlock] is drawn only once that reward is
 * unlocked; one with [hiddenBy] is put away while something is worn in that slot. A layer with [gear] is not painted for
 * the character: it is the overlay of whatever is worn in that slot (`art_gear_<item>`), drawn at this depth.
 */
data class LayerSpec(
    val name: String,
    val motion: Motion,
    val unlock: String? = null,
    val hiddenBy: Slot? = null,
    val gear: Slot? = null,
    /** Painted for some characters of this shape and not others (a person's shadow). */
    val optional: Boolean = false,
) {
    val isFace: Boolean get() = motion == Motion.FACE
}

/** The five faces a character can make, as layer names. */
data class Faces(
    val eyeOpen: String = "eye_open",
    val eyeClosed: String = "eye_closed",
    val mouthCalm: String = "mouth_calm",
    val mouthHappy: String = "mouth_happy",
    val mouthTalk: String = "mouth_talk",
) {
    val all: List<String> get() = listOf(eyeOpen, eyeClosed, mouthCalm, mouthHappy, mouthTalk).distinct()
}

/**
 * A layered character: its layers bottom to top, its faces, its shape, and where it bends. The app builds what it draws
 * from this, the art review tool stacks the same layers, and the layer checks read it, so all three agree.
 */
data class RigSpec(
    val id: String,
    val layers: List<LayerSpec>,
    val faces: Faces = Faces(),
    val aspect: Float = 1f,
    val neck: Pivot = Pivot(0.55f, 0.55f),
    val tailRoot: Pivot = Pivot(0.36f, 0.72f),
    val shoulder: Pivot = Pivot(0.62f, 0.6f),
    val wingRoot: Pivot = Pivot(0.45f, 0.43f),
    /** Floats up and down instead of standing (ghosts, fairies, bats, the Ink Shadow). */
    val hover: Boolean = false,
    /** The whole figure sways as one, so tails, arms and wings stay joined to a body that sways. */
    val swayAll: Boolean = false,
) {
    /** Every picture this character needs painted (not gear overlays). */
    val painted: List<String> get() = layers.filter { it.gear == null && !it.isFace && !it.optional }.map { "art_${id}_${it.name}" } + faces.all.map { "art_${id}_$it" }
}

/**
 * Where things stand on a backdrop (16:9, drawn to fill the screen), as fractions of its width and height. Backdrops are
 * painted to this: the floor band is where feet go, so it is ground (not water or sky); the left third is the hero's
 * side; the right is for visitors, and the bottom right holds the picture choices, so nothing important is painted there.
 */
object Stage {
    const val ASPECT = 16f / 9f

    /** The floor band: where the cast's feet are, from this far down to that far down. */
    const val FLOOR_TOP = 0.78f
    const val FLOOR_BOTTOM = 0.98f

    /** The hero's side, and the visitors' side. */
    const val HERO_RIGHT = 0.4f
    const val VISITOR_LEFT = 0.55f

    /** Where the picture choices sit (left, top): keep it quiet. */
    const val CHOICES_LEFT = 0.42f
    const val CHOICES_TOP = 0.66f
}

/** Every character rig the game draws. */
object ArtManifest {
    private fun dragon(id: String) = RigSpec(
        id,
        listOf(
            LayerSpec("shadow", Motion.STILL), LayerSpec("wing_back", Motion.WING), LayerSpec("tail", Motion.TAIL),
            LayerSpec("leg_back", Motion.STILL), LayerSpec("body", Motion.BODY), LayerSpec("leg_front", Motion.STILL),
            LayerSpec("arm", Motion.ARM), LayerSpec("head", Motion.HEAD), LayerSpec("face", Motion.FACE),
            // The near wing is drawn over the head, so the head never hides it.
            LayerSpec("wing_front", Motion.WING),
        ),
        neck = Pivot(0.6f, 0.55f), shoulder = Pivot(0.64f, 0.6f),
    )

    val babyDragon = dragon("dragon_baby")
    val bigDragon = dragon("dragon_big")

    /**
     * A hero of a class. Layers go in a fixed order by where they sit on the body, never in the order the bag lists them:
     * shadow, cape, legs, boots, back arm, body, body armor (which breathes with the body), head, face, head gear, then the
     * front arm and what is held in it. Head gear and a held item replace the class's own hat and weapon.
     */
    fun hero(heroClass: String) = RigSpec(
        "hero_$heroClass",
        listOf(
            LayerSpec("shadow", Motion.STILL), LayerSpec("cape", Motion.BODY, unlock = "star_cape"), LayerSpec("legs", Motion.STILL),
            LayerSpec("feet", Motion.STILL, gear = Slot.FEET), LayerSpec("arm_back", Motion.BODY), LayerSpec("body", Motion.BODY),
            LayerSpec("armor", Motion.BODY, gear = Slot.BODY), LayerSpec("head", Motion.HEAD), LayerSpec("face", Motion.FACE),
            LayerSpec("helmet", Motion.HEAD, gear = Slot.HEAD), LayerSpec("hat", Motion.HEAD, hiddenBy = Slot.HEAD),
            LayerSpec("feather", Motion.HEAD, unlock = "feather_hat", hiddenBy = Slot.HEAD),
            LayerSpec("gear", Motion.ARM, hiddenBy = Slot.HAND), LayerSpec("arm_front", Motion.ARM),
            LayerSpec("held", Motion.ARM, gear = Slot.HAND),
        ),
        shoulder = Pivot(0.6f, 0.6f),
    )

    val heroes = listOf("knight", "wizard", "ranger", "guardian", "spellkeeper").map { hero(it) }

    val ruby = RigSpec(
        "ruby",
        listOf(
            LayerSpec("shadow", Motion.STILL), LayerSpec("cape", Motion.BODY), LayerSpec("legs", Motion.STILL),
            LayerSpec("arm_back", Motion.BODY), LayerSpec("body", Motion.BODY), LayerSpec("head", Motion.HEAD),
            LayerSpec("face", Motion.FACE), LayerSpec("hat", Motion.HEAD), LayerSpec("arm_front", Motion.ARM),
        ),
    )

    val goblin = RigSpec(
        "goblin",
        listOf(LayerSpec("shadow", Motion.STILL), LayerSpec("body", Motion.BODY), LayerSpec("head", Motion.HEAD), LayerSpec("face", Motion.FACE)),
        faces = Faces(mouthCalm = "mouth_scared"),
        neck = Pivot(0.5f, 0.6f),
    )

    /** A one-piece character that sways from its feet: the wizard, the Ink Shadow, and every person and monster ([person]). */
    private fun onePiece(id: String, aspect: Float) = RigSpec(
        id,
        listOf(LayerSpec("shadow", Motion.STILL, optional = true), LayerSpec("body", Motion.HEAD), LayerSpec("face", Motion.FACE)),
        faces = Faces(mouthHappy = "mouth_calm"),
        aspect = aspect, neck = Pivot(0.5f, 0.95f),
    )

    val wizard = onePiece("wizard", 240f / 260f)
    val shadow = onePiece("shadow", 1f)

    /**
     * A person or monster of the open content, painted as `art_<art>_body` and its faces. Moving parts are painted as
     * their own layers where a character has them (see art/src/cast.py rig()): wings and tail behind the body, the arm
     * over it, with pivots where the art roots them.
     */
    fun person(art: String) = RigSpec(
        art,
        listOf(
            LayerSpec("shadow", Motion.SHADOW, optional = true),
            LayerSpec("wing_left", Motion.WING, optional = true),
            LayerSpec("wing_right", Motion.WING_MIRROR, optional = true),
            LayerSpec("tail", Motion.TAIL, optional = true),
            LayerSpec("body", Motion.STILL),
            LayerSpec("arm", Motion.ARM, optional = true),
            LayerSpec("face", Motion.FACE),
        ),
        faces = Faces(mouthHappy = "mouth_calm"),
        aspect = 240f / 260f, neck = Pivot(0.5f, 0.95f),
        tailRoot = Pivot(0.70f, 0.84f), shoulder = Pivot(0.63f, 0.62f), wingRoot = Pivot(0.45f, 0.45f),
        hover = ArtAliases.hovers(art), swayAll = true,
    )

    val all: List<RigSpec> get() = listOf(babyDragon, bigDragon) + heroes + listOf(ruby, goblin, wizard, shadow)

    /** The manifest as JSON, for the art review tool (`scripts/art-review.py`). */
    fun json(people: List<String>): String = buildString {
        fun q(s: String) = "\"" + s.replace("\\", "\\\\").replace("\"", "\\\"") + "\""
        fun p(v: Pivot) = "[${v.x}, ${v.y}]"
        fun rig(r: RigSpec) = buildString {
            append("{\"id\": ${q(r.id)}, \"aspect\": ${r.aspect}, \"neck\": ${p(r.neck)}, \"tailRoot\": ${p(r.tailRoot)}, ")
            append("\"shoulder\": ${p(r.shoulder)}, \"wingRoot\": ${p(r.wingRoot)}, \"faces\": [${r.faces.all.joinToString { q(it) }}], ")
            append("\"mouthCalm\": ${q(r.faces.mouthCalm)}, \"eyeOpen\": ${q(r.faces.eyeOpen)}, \"layers\": [")
            append(
                r.layers.joinToString { l ->
                    "{\"name\": ${q(l.name)}, \"motion\": ${q(l.motion.name)}" + (l.gear?.let { ", \"gear\": ${q(it.name)}" } ?: "") +
                        (l.unlock?.let { ", \"unlock\": ${q(it)}" } ?: "") + (l.hiddenBy?.let { ", \"hiddenBy\": ${q(it.name)}" } ?: "") + (if (l.optional) ", \"optional\": true" else "") + "}"
                },
            )
            append("]}")
        }
        append("{\n\"stage\": {\"aspect\": ${Stage.ASPECT}, \"floor\": [${Stage.FLOOR_TOP}, ${Stage.FLOOR_BOTTOM}], \"heroRight\": ${Stage.HERO_RIGHT}, ")
        append("\"visitorLeft\": ${Stage.VISITOR_LEFT}, \"choices\": [${Stage.CHOICES_LEFT}, ${Stage.CHOICES_TOP}]},\n")
        append("\"rigs\": [\n")
        append((all + people.distinct().map { person(it) }).joinToString(",\n") { rig(it) })
        append("\n]}\n")
    }
}

/** Writes the manifest for the art review tool: `./gradlew :engine:artManifest`. */
fun main(args: Array<String>) {
    val people = com.littledungeon.engine.rpg.content.Content.let { c ->
        (c.npcs.map { it.art } + c.monsters.map { it.art }).map { com.littledungeon.engine.rpg.content.ArtAliases.resolve(it) }
            .filter { a -> ArtManifest.all.none { it.id == a } }
    }
    val out = File(args.firstOrNull() ?: "build/art/manifest.json")
    out.parentFile?.mkdirs()
    out.writeText(ArtManifest.json(people))
    println("Wrote ${out.path}")
}

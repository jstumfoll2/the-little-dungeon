package com.littledungeon.engine.rpg.story

import com.littledungeon.engine.rpg.world.WorldMemory

/**
 * One chapter of a book: the story it tells, and the chapters that must be finished before it opens. A chapter whose story
 * is not in the game yet is left out, so a book can name its whole plan before every story is written.
 */
data class Chapter(val arcId: String, val needs: List<String> = emptyList(), val repeatable: Boolean = true)

/**
 * A book of the Storybook: [chapters] played in any order their [Chapter.needs] allow, then [finale], which opens only once
 * every other chapter in the game is done. Every ending brings home one page; the finale brings home the last of [pages].
 */
data class Book(val id: String, val title: String, val pages: Int, val chapters: List<Chapter>, val finale: String? = null) {
    val arcIds: List<String> get() = chapters.map { it.arcId } + listOfNotNull(finale)
}

/** Every book, in the order they are read. */
data class Campaign(val books: List<Book>) {
    init {
        require(books.isNotEmpty()) { "a campaign needs a book" }
        val ids = books.flatMap { it.arcIds }
        require(ids.size == ids.toSet().size) { "two chapters share the id ${ids.groupBy { it }.filter { it.value.size > 1 }.keys.first()}: a story belongs to one book" }
    }

    val first: Book get() = books.first()

    fun book(id: String?): Book = books.firstOrNull { it.id == id } ?: first

    /** The book a story belongs to, if any. */
    fun bookOf(arcId: String): Book? = books.firstOrNull { arcId in it.arcIds }

    /** The book after [book], or null when it is the last one. */
    fun after(book: Book): Book? = books.getOrNull(books.indexOf(book) + 1)

    /**
     * A world as this build keeps it. A world saved before books (no [WorldMemory.book]) becomes the first book: the stories
     * it finished are its chapters done, and the pages of the old five-page book stay home.
     */
    fun settle(world: WorldMemory): WorldMemory {
        if (world.book != null) return world
        val book = first
        val done = world.arcsDone.keys.filter { it in book.arcIds }.toSet()
        val pages = maxOf(world.pages % LEGACY_PAGES, done.size).coerceAtMost(book.pages - 1)
        return world.copy(book = book.id, bookPages = pages, chaptersDone = done)
    }

    /** "Chapter N": the page the next ending brings home. */
    fun chapter(world: WorldMemory): Int = (settle(world).bookPages + 1).coerceAtMost(book(settle(world).book).pages)

    /** The stories open now, given which are in the game ([inGame]). */
    fun open(world: WorldMemory, inGame: Set<String>): List<String> {
        val w = settle(world)
        val book = book(w.book)
        val chapters = book.chapters.filter { it.arcId in inGame }
        val finale = book.finale?.takeIf { it in inGame }
        // When every other chapter is done, the finale is the only way on.
        if (finale != null && finale !in w.chaptersDone && chapters.all { it.arcId in w.chaptersDone }) return listOf(finale)
        val open = chapters.filter { c -> c.needs.all { it in w.chaptersDone || it !in inGame } && (c.repeatable || c.arcId !in w.chaptersDone) }
        // A book whose finale is not written yet, or finished: its chapters to play again.
        return open.map { it.arcId }.ifEmpty { chapters.map { it.arcId } + listOfNotNull(finale) }
    }

    /**
     * The world after [arcId] has ended: a page home, the chapter done, and after the finale the book is finished and the next
     * one begins. [Ended.bookDone] says whether this ending finished the book.
     */
    fun ended(world: WorldMemory, arcId: String): Ended {
        val w = settle(world)
        val book = book(w.book)
        val isFinale = arcId == book.finale
        val pages = if (isFinale) book.pages else (w.bookPages + 1).coerceAtMost(book.pages - 1)
        val after = w.copy(pages = w.pages + 1, bookPages = pages, chaptersDone = w.chaptersDone + arcId)
        if (!isFinale) return Ended(after, book, null)
        val next = after(book)
        return Ended(
            after.copy(
                booksDone = after.booksDone + book.id,
                book = next?.id ?: book.id,
                bookPages = if (next != null) 0 else pages,
                chaptersDone = if (next != null) emptySet() else after.chaptersDone,
            ),
            book, next,
            bookDone = true,
        )
    }

    data class Ended(val world: WorldMemory, val book: Book, val next: Book?, val bookDone: Boolean = false)

    companion object {
        /** The book before books: five pages, then it began again. */
        const val LEGACY_PAGES = 5
    }
}

/** The books of the Storybook. Chapters name stories still being written; they join their book when their pack does. */
object CoreBooks {
    val bookOne = Book(
        id = "book_one",
        title = "The Fading Storybook",
        pages = 6,
        chapters = listOf(
            Chapter("missing_pages"),
            Chapter("dragon_peak", needs = listOf("missing_pages")),
            Chapter("thousand_lanterns", needs = listOf("missing_pages")),
            Chapter("quiet_river", needs = listOf("missing_pages")),
            Chapter("rubys_quest", needs = listOf("missing_pages", "dragon_peak", "thousand_lanterns", "quiet_river")),
        ),
        finale = "ink_shadow",
    )

    val bookTwo = Book(
        id = "book_two",
        title = "The Hero's Own Story",
        pages = 5,
        chapters = listOf(
            Chapter("goblin_king"),
            Chapter("rascal_disguise", needs = listOf("goblin_king")),
            Chapter("great_race", needs = listOf("goblin_king")),
            Chapter("winter_market", needs = listOf("goblin_king")),
        ),
        finale = "lost_baby_dragon",
    )

    val all = listOf(bookOne, bookTwo)
}

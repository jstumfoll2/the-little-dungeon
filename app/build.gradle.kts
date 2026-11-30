import java.time.Duration
import org.gradle.api.tasks.testing.logging.TestExceptionFormat

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.compose)
}

/**
 * Writes ArtTable.kt: every picture in drawable-nodpi by name, so open content finds its art
 * (Art.byName) with a plain lookup instead of reading R.drawable by reflection.
 */
abstract class ArtTableTask : DefaultTask() {
    @get:InputDirectory
    @get:PathSensitive(PathSensitivity.RELATIVE)
    abstract val pictures: DirectoryProperty

    @get:OutputDirectory
    abstract val out: DirectoryProperty

    @TaskAction
    fun write() {
        val names = pictures.get().asFile.listFiles().orEmpty().map { it.name.substringBefore('.') }
            .filter { Regex("[a-z][a-z0-9_]*").matches(it) }.distinct().sorted()
        val dir = out.get().asFile.resolve("com/littledungeon/ui/art")
        dir.deleteRecursively()
        dir.mkdirs()
        // Split into small functions so no one method grows too big as the art grows.
        val chunks = names.chunked(200)
        val text = buildString {
            appendLine("// Made by the artTable task in app/build.gradle.kts. Do not edit.")
            appendLine("package com.littledungeon.ui.art")
            appendLine()
            appendLine("import com.littledungeon.R")
            appendLine()
            appendLine("internal object ArtTable {")
            appendLine("    const val SIZE = ${names.size}")
            appendLine()
            appendLine("    /** The picture called [name], or null if this build has none. */")
            appendLine("    fun id(name: String): Int? = " + chunks.indices.joinToString(" ?: ") { "part$it(name)" } + (if (chunks.isEmpty()) "null" else ""))
            chunks.forEachIndexed { i, part ->
                appendLine()
                appendLine("    private fun part$i(name: String): Int? = when (name) {")
                part.forEach { appendLine("        \"$it\" -> R.drawable.$it") }
                appendLine("        else -> null")
                appendLine("    }")
            }
            appendLine("}")
        }
        dir.resolve("ArtTable.kt").writeText(text)
    }
}

val artTable = tasks.register<ArtTableTask>("artTable") {
    pictures.set(layout.projectDirectory.dir("src/main/res/drawable-nodpi"))
}

androidComponents {
    onVariants { variant -> variant.sources.kotlin?.addGeneratedSourceDirectory(artTable, ArtTableTask::out) }
}

android {
    namespace = "com.littledungeon"
    compileSdk = 36

    defaultConfig {
        applicationId = "io.github.jstumfoll2.thelittledungeon"
        minSdk = 26
        targetSdk = 36
        // CI passes -PbuildNumber on main (one more for every merge), so each release installs over the last one.
        val buildNumber = (findProperty("buildNumber") as String?)?.toIntOrNull() ?: 0
        versionCode = 5 + buildNumber
        versionName = "0.5.$buildNumber"

        // The narrator voice ships for 64-bit ARM phones and the older 32-bit ones (some Fire tablets).
        ndk { abiFilters += listOf("arm64-v8a", "armeabi-v7a") }
    }

    // The voice model and the recorded sentences and sounds are read straight from the APK;
    // compressing them would only slow loading (and sound files are compressed already).
    androidResources {
        noCompress += listOf("onnx", "bin", "ogg")
    }

    // A shared debug key, so every build from CI installs over the last one without
    // uninstalling (which would erase progress). Debug keys aren't secret; F-Droid signs its own.
    signingConfigs {
        getByName("debug") {
            storeFile = file("debug.keystore")
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }

    buildTypes {
        // The build that is released: optimized and not debuggable, which makes the screens and animations much smoother.
        // It is signed with the same shared key as the debug build, so it installs over every earlier build and keeps progress.
        release {
            isMinifyEnabled = true
            // Every picture is named in the generated ArtTable, so shrinking would keep them all anyway.
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("debug")
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    buildFeatures {
        compose = true
    }

    // The screenshot tests draw the real screens with the real pictures (Robolectric).
    testOptions {
        unitTests {
            isIncludeAndroidResources = true
            all {
                it.maxHeapSize = "3g"
                // Say what is being drawn as it goes, so a slow or stuck screen shows up in the CI log.
                it.testLogging { events("started", "passed", "failed", "skipped"); showStandardStreams = true; exceptionFormat = TestExceptionFormat.FULL }
                it.timeout.set(Duration.ofMinutes(20))
            }
        }
    }
}

dependencies {
    implementation(project(":engine"))

    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.lifecycle.runtime.compose)
    implementation(libs.androidx.lifecycle.viewmodel.compose)

    implementation(platform(libs.androidx.compose.bom))
    implementation(libs.androidx.compose.ui)
    implementation(libs.androidx.compose.ui.graphics)
    implementation(libs.androidx.compose.foundation)
    implementation(libs.androidx.compose.material3)
    implementation(libs.androidx.compose.ui.tooling.preview)
    debugImplementation(libs.androidx.compose.ui.tooling)
    // Installs the startup profiles Compose ships with, so a sideloaded APK is smooth from its first launch.
    implementation(libs.androidx.profileinstaller)

    testImplementation(libs.junit)
    testImplementation(libs.robolectric)
    testImplementation(platform(libs.androidx.compose.bom))
    testImplementation(libs.androidx.compose.ui.test.junit4)
}

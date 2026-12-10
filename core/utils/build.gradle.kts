plugins {
    id("android-library-convention")
    id("com.android.library")
}

android {
    namespace = "dev.diegoflassa.bipsale.core.utils"
}

// Log helpers and isDebug, for :app. This module depends on no other project module.
dependencies {
    // Common
    implementation(libs.ax.core.ktx)

    testImplementation(libs.junit)
    testImplementation(libs.com.google.truth)
}

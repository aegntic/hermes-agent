# ProGuard / R8 Rules for Compose + Gson + Domain

## Minimal Working Rules

```proguard
# Compose runtime & UI
-keep class androidx.compose.** { *; }
-keep class androidx.compose.runtime.** { *; }
-keep class androidx.compose.ui.** { *; }
-keep class androidx.compose.material3.** { *; }
-keep class androidx.compose.foundation.** { *; }
-keep class androidx.compose.animation.** { *; }

# Gson (reflection-based serialization)
-keep class com.google.gson.** { *; }
-keep class * implements com.google.gson.TypeAdapterFactory
-keep class * implements com.google.gson.JsonSerializer
-keep class * implements com.google.gson.JsonDeserializer

# Domain models (used via reflection in JSON parsing)
-keep class com.thresholdinc.luxe.domain.** { *; }
-keep class com.thresholdinc.luxe.core.** { *; }

# Kotlin coroutines
-keep class kotlinx.coroutines.** { *; }

# OkHttp (if used for cloud LLM endpoint)
-keep class okhttp3.** { *; }
-keep class okio.** { *; }

# SQLCipher (native libs loaded via System.loadLibrary)
-keep class net.sqlcipher.** { *; }

# Prevent R8 from removing unused resources referenced dynamically
-keep class * extends android.app.Application
-keep class * extends android.content.ContentProvider
-keep class * extends android.app.Service
-keep class * extends android.content.BroadcastReceiver

# Keep Parcelable / Serializable implementations
-keep class * implements android.os.Parcelable { *; }
-keep class * implements java.io.Serializable { *; }

# Annotation processing (if using @Serializable, @Parcelize, etc.)
-keepattributes *Annotation*,Signature,InnerClasses,EnclosingMethod

# Optimize: remove unused code but keep the above
-dontwarn kotlinx.coroutines.**
-dontwarn okhttp3.**
-dontwarn net.sqlcipher.**
```

## In app/build.gradle

```groovy
buildTypes {
    release {
        signingConfig signingConfigs.release
        minifyEnabled true
        shrinkResources true
        proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
    }
    debug {
        minifyEnabled false
    }
}
```

## Verification

```bash
# Build release and verify no crashes
./gradlew clean bundleRelease --no-daemon

# Check mapping file for kept classes
cat app/build/outputs/mapping/release/mapping.txt | grep -E "com.thresholdinc.luxe|androidx.compose" | head -20
```

## Gotchas

- `minifyEnabled true` + `shrinkResources true` together — resources referenced only via reflection (Compose previews, etc.) may be removed
- Compose preview classes in `debugImplementation` are fine; they don't ship in release
- If using `@Preview` annotations in production code, add `-keep class * { @androidx.compose.ui.tooling.preview.Preview *; }`
- Gson field naming: if using `@SerializedName`, keep the fields. Default field-based serialization works with `-keepclassmembers`
- R8 may inline `LuxeCore.enforceJson()` — the `Unchecked cast` warnings are fine, but ensure the method isn't stripped
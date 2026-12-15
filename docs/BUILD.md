# Android native foundation

This builds a JNI diagnostic application, not Dead Air itself.

Proposed toolchain: JDK 17, Gradle 8.9, Android Gradle Plugin 8.7.3, SDK 35, NDK 27.0.12077973, CMake 3.22.1. Install the SDK/NDK and CMake through Android Studio, configure ANDROID_HOME or local.properties, and use an installed Gradle distribution (no Gradle wrapper is bundled yet).

From the repository root:

```sh
gradle -p android :app:assembleDebug
```

Expected output: android/app/build/outputs/apk/debug/app-debug.apk. ARM64 only; minimum Android API 26. The application reports JNI load and Vulkan feature availability. This does not initialize Vulkan or load the game.

There is no automatic build workflow. Compilation and device testing remain pending.

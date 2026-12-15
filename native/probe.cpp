#include <jni.h>
#include <cstdint>

static_assert(sizeof(void*) == 8, "64-bit target required");
#if !defined(__aarch64__)
#error ARM64 target required
#endif

extern "C" JNIEXPORT jstring JNICALL
Java_org_deadair_android_MainActivity_nativeStatus(JNIEnv* env, jclass) {
    return env->NewStringUTF("JNI OK; ARM64 native probe loaded");
}

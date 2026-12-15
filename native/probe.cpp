#include <jni.h>
#include <vulkan/vulkan.h>
#include <string>

static_assert(sizeof(void*) == 8, "64-bit target required");
#if !defined(__aarch64__)
#error ARM64 target required
#endif

extern "C" JNIEXPORT jstring JNICALL
Java_org_deadair_android_MainActivity_nativeStatus(JNIEnv* env, jclass) {
    VkApplicationInfo app{};
    app.sType = VK_STRUCTURE_TYPE_APPLICATION_INFO;
    app.pApplicationName = "Dead Air Android diagnostics";
    app.apiVersion = VK_API_VERSION_1_0;
    VkInstanceCreateInfo info{};
    info.sType = VK_STRUCTURE_TYPE_INSTANCE_CREATE_INFO;
    info.pApplicationInfo = &app;
    VkInstance instance = VK_NULL_HANDLE;
    const VkResult created = vkCreateInstance(&info, nullptr, &instance);
    std::string status = "JNI OK; ARM64";
    if (created != VK_SUCCESS) {
        status += "\nVulkan instance creation failed: " + std::to_string(created);
    } else {
        uint32_t count = 0;
        const VkResult enumerated = vkEnumeratePhysicalDevices(instance, &count, nullptr);
        status += "\nVulkan instance created";
        if (enumerated == VK_SUCCESS) status += "\nPhysical devices: " + std::to_string(count);
        else status += "\nDevice enumeration failed: " + std::to_string(enumerated);
        vkDestroyInstance(instance, nullptr);
    }
    return env->NewStringUTF(status.c_str());
}

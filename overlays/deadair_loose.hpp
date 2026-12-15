#pragma once
// Original Dead Air Android integration code. Included inside the upstream host's
// private namespace, after its SAF discovery and archive mirror declarations.
namespace da_loose {
namespace fs = std::filesystem;
bool safe_component(const std::string& value) {
    return !value.empty() && value != "." && value != ".." &&
           value.find_first_of("\\/:") == std::string::npos;
}
bool is_loose(const std::string& relative) {
    const auto slash = relative.find('/');
    return slash != std::string::npos && LowerName(relative.substr(0, slash)) == "gamedata";
}
bool copy_file(const SafDiscoveredFile& file, const fs::path& target) {
    const int fd = AndroidSafOpenFile(file.path.c_str());
    if (fd < 0) return false;
    struct CloseFd { int fd; ~CloseFd() { close(fd); } } guard{fd};
    std::ofstream out(target, std::ios::binary | std::ios::trunc);
    if (!out) return false;
    std::array<char, 65536> buffer{};
    std::uint64_t total = 0;
    for (;;) {
        const auto n = read(fd, buffer.data(), buffer.size());
        if (n < 0 && errno == EINTR) continue;
        if (n < 0) return false;
        if (n == 0) break;
        out.write(buffer.data(), n);
        if (!out) return false;
        total += static_cast<std::uint64_t>(n);
    }
    out.close();
    return bool(out) && (file.size < 0 || total == static_cast<std::uint64_t>(file.size));
}
bool stage(const std::string& mirrorRoot, const GameLayout& layout,
           const std::vector<SafDiscoveredFile>& files, size_t& count) {
    count = 0;
    try {
        const fs::path root(mirrorRoot), live = root / "gamedata";
        const fs::path incoming = root / ".da-gamedata-incoming";
        const fs::path backup = root / ".da-gamedata-backup";
        // Never delete arbitrary content or follow a replaced directory symlink.
        auto owned = [](const fs::path& p) {
            return fs::is_directory(fs::symlink_status(p)) &&
                fs::is_regular_file(fs::symlink_status(p / ".da-owned"));
        };
        if (fs::symlink_status(backup).type() != fs::file_type::not_found) {
            if (!owned(backup)) return false;
            if (!fs::exists(live)) fs::rename(backup, live);
            else if (owned(live)) fs::remove_all(backup);
            else return false;
        }
        if (fs::symlink_status(incoming).type() != fs::file_type::not_found) {
            if (!owned(incoming)) return false;
            fs::remove_all(incoming);
        }
        if (!fs::is_directory(fs::symlink_status(live))) return false;
        // First boot: the upstream fixture directory contains only its marker.
        if (!owned(live)) {
            for (const auto& entry : fs::directory_iterator(live)) {
                if (entry.path().filename() != "android_smoke.txt" ||
                    !fs::is_regular_file(entry.symlink_status())) return false;
            }
            std::ofstream mark(live / ".da-owned");
            if (!mark) return false;
        }
        // Keep enough capacity for the new copy while the previous tree remains live.
        const auto capacity = fs::space(root).available;
        std::uintmax_t remaining = capacity;
        for (const auto& file : files) {
            if (!is_loose(PathRelativeToRoot(file.path, layout.gameRoot)) || file.size < 0)
                continue;
            const auto bytes = static_cast<std::uintmax_t>(file.size);
            if (bytes > remaining) {
                __android_log_write(ANDROID_LOG_ERROR, LogTag, "Insufficient private storage for loose gamedata");
                return false;
            }
            remaining -= bytes;
        }
        fs::create_directory(incoming);
        { std::ofstream mark(incoming / ".da-owned"); if (!mark) return false; }
        fs::copy_file(live / "android_smoke.txt", incoming / "android_smoke.txt");
        std::unordered_set<std::string> seen;
        for (const auto& file : files) {
            auto relative = PathRelativeToRoot(file.path, layout.gameRoot);
            if (!is_loose(relative)) continue;
            const auto leaf = relative.substr(relative.find('/') + 1);
            fs::path target = incoming;
            std::istringstream parts(leaf);
            std::string component;
            while (std::getline(parts, component, '/')) {
                if (!safe_component(component)) return false;
                target /= LowerName(component);
            }
            const auto key = target.lexically_relative(incoming).generic_string();
            if (key.empty() || key == ".da-owned" || key == "android_smoke.txt" ||
                !seen.insert(key).second) return false;
            fs::create_directories(target.parent_path());
            if (!copy_file(file, target)) {
                __android_log_print(ANDROID_LOG_ERROR, LogTag,
                    "Dead Air loose resource copy failed after %zu successful files", count);
                return false;
            }
            ++count;
        }
        fs::rename(live, backup);
        try { fs::rename(incoming, live); }
        catch (...) { fs::rename(backup, live); throw; }
        fs::remove_all(backup);
        return true;
    } catch (const std::exception& e) {
        __android_log_print(ANDROID_LOG_ERROR, LogTag, "Dead Air loose data staging: %s", e.what());
        return false;
    }
}
} // namespace da_loose

#include "platform.hpp"
#include <algorithm>
#include <cctype>
#include <stdexcept>
#include <string>
#include <system_error>

namespace deadair {
namespace fs = std::filesystem;
static std::string lower(std::string value) {
    for (auto& ch : value) ch = static_cast<char>(std::tolower(static_cast<unsigned char>(ch)));
    return value;
}
static bool archive_name(const std::string& name) {
    const auto dot = name.rfind(".db");
    if (dot == std::string::npos) return false;
    const auto suffix = name.substr(dot + 3);
    return suffix.empty() || (suffix.size() <= 3 &&
        std::all_of(suffix.begin(), suffix.end(), [](unsigned char ch) {
            return std::isalnum(ch) != 0;
        }));
}
DataLayout inspect_data(const fs::path& root) {
    if (!fs::is_directory(root)) throw std::invalid_argument("Game root is not a directory");
    DataLayout layout;
    for (const auto& entry : fs::recursive_directory_iterator(root)) {
        if (entry.is_symlink()) continue;
        auto name = lower(entry.path().filename().string());
        if (entry.is_directory() && name == "gamedata") layout.loose_gamedata = true;
        if (!entry.is_regular_file()) continue;
        if (name == "fsgame.ltx") layout.configs.push_back(entry.path().lexically_relative(root));
        if (archive_name(name)) layout.archives.push_back(entry.path().lexically_relative(root));
    }
    std::sort(layout.archives.begin(), layout.archives.end());
    std::sort(layout.configs.begin(), layout.configs.end());
    return layout;
}
}

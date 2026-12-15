#pragma once
#include <filesystem>
#include <vector>

namespace deadair {
struct DataLayout {
    std::vector<std::filesystem::path> archives;
    std::vector<std::filesystem::path> configs;
    bool loose_gamedata = false;
};
DataLayout inspect_data(const std::filesystem::path& root);
}

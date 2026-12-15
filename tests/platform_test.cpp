#include "../native/platform.hpp"
#include <chrono>
#include <filesystem>
#include <fstream>
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    namespace fs = std::filesystem;
    const auto nonce = std::chrono::steady_clock::now().time_since_epoch().count();
    const fs::path root = std::string(argv[1]) + "-" + std::to_string(nonce);
    if (!fs::create_directory(root)) return 3;
    fs::create_directory(root / "gamedata");
    fs::create_directory(root / "resources");
    std::ofstream(root / "fsgame.ltx").put('\n');
    std::ofstream(root / "resources" / "textures.db0").put('\n');
    std::ofstream(root / "gamedata.db1.ntp").put('\n');
    std::ofstream(root / "readme.txt").put('\n');
    const auto layout = deadair::inspect_data(root);
    const bool ok = layout.loose_gamedata && layout.configs.size() == 1 &&
        layout.archives.size() == 1 &&
        layout.archives[0] == fs::path("resources") / "textures.db0";
    fs::remove_all(root);
    if (!ok) return 1;
    std::cout << "Data layout fixture passed\n";
}

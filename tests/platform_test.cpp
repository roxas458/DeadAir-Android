#include "../native/platform.hpp"
#include <cassert>
#include <filesystem>
#include <fstream>
#include <iostream>

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    namespace fs = std::filesystem;
    const fs::path root = argv[1];
    if (!fs::create_directory(root)) return 3;
    fs::create_directory(root / "gamedata");
    fs::create_directory(root / "resources");
    std::ofstream(root / "fsgame.ltx").put('\n');
    std::ofstream(root / "resources" / "textures.db0").put('\n');
    std::ofstream(root / "gamedata.db1.ntp").put('\n');
    std::ofstream(root / "readme.txt").put('\n');
    const auto layout = deadair::inspect_data(root);
    assert(layout.loose_gamedata);
    assert(layout.configs.size() == 1);
    assert(layout.archives.size() == 1);
    assert(layout.archives[0] == fs::path("resources") / "textures.db0");
    std::cout << "Data layout fixture passed\n";
}

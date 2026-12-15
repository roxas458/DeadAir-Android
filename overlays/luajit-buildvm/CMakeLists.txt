# Native host generator for the pinned LuaJIT source tree.
# The generator runs on the build host and emits target VM code.
cmake_minimum_required(VERSION 3.22)
project(buildvm LANGUAGES C)
if(NOT IS_DIRECTORY "${LUAJIT_DIR}")
    message(FATAL_ERROR "LUAJIT_DIR must identify LuaJIT/src")
endif()
if(NOT EXISTS "${BUILDVM_ARCH}")
    message(FATAL_ERROR "Generated buildvm_arch.h missing: ${BUILDVM_ARCH}")
endif()
get_filename_component(BUILDVM_ARCH_DIR "${BUILDVM_ARCH}" DIRECTORY)
separate_arguments(HOST_ACFLAGS NATIVE_COMMAND "${HOST_ACFLAGS}")
separate_arguments(HOST_ALDFLAGS NATIVE_COMMAND "${HOST_ALDFLAGS}")
add_executable(buildvm
    "${LUAJIT_DIR}/host/buildvm.c"
    "${LUAJIT_DIR}/host/buildvm_asm.c"
    "${LUAJIT_DIR}/host/buildvm_fold.c"
    "${LUAJIT_DIR}/host/buildvm_lib.c"
    "${LUAJIT_DIR}/host/buildvm_peobj.c"
    "${BUILDVM_ARCH}"
)
target_include_directories(buildvm PRIVATE "${LUAJIT_DIR}" "${BUILDVM_ARCH_DIR}")
target_compile_options(buildvm PRIVATE ${HOST_ACFLAGS})
target_link_options(buildvm PRIVATE ${HOST_ALDFLAGS})
if(MSVC)
    target_compile_definitions(buildvm PRIVATE _CRT_SECURE_NO_WARNINGS)
elseif(UNIX)
    target_link_libraries(buildvm PRIVATE m)
endif()

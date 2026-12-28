cmake_minimum_required(VERSION 3.22)
project(kwin_effect_liquidglass VERSION 0.1.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})

include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

find_package(Qt6 6.7 REQUIRED COMPONENTS Core Gui Widgets DBus OpenGL)
find_package(KF6 6.10 REQUIRED COMPONENTS Config CoreAddons WindowSystem I18n)
find_package(KWin REQUIRED)
find_package(epoxy REQUIRED)

find_program(WAYLAND_SCANNER_EXECUTABLE NAMES wayland-scanner)
set(LIQUID_GLASS_GENERATED_SOURCES)
if(WAYLAND_SCANNER_EXECUTABLE)
    set(LIQUID_GLASS_PROTOCOL "${CMAKE_CURRENT_SOURCE_DIR}/vibed-liquid-glass.xml")
    set(LIQUID_GLASS_PROTOCOL_CODE "${CMAKE_CURRENT_BINARY_DIR}/vibed-liquid-glass-protocol.c")
    set(LIQUID_GLASS_PROTOCOL_HEADER "${CMAKE_CURRENT_BINARY_DIR}/vibed-liquid-glass-server-protocol.h")
    add_custom_command(
        OUTPUT "${LIQUID_GLASS_PROTOCOL_CODE}" "${LIQUID_GLASS_PROTOCOL_HEADER}"
        COMMAND "${WAYLAND_SCANNER_EXECUTABLE}" private-code "${LIQUID_GLASS_PROTOCOL}" "${LIQUID_GLASS_PROTOCOL_CODE}"
        COMMAND "${WAYLAND_SCANNER_EXECUTABLE}" server-header "${LIQUID_GLASS_PROTOCOL}" "${LIQUID_GLASS_PROTOCOL_HEADER}"
        DEPENDS "${LIQUID_GLASS_PROTOCOL}"
    )
    list(APPEND LIQUID_GLASS_GENERATED_SOURCES
        "${LIQUID_GLASS_PROTOCOL_CODE}"
        "${LIQUID_GLASS_PROTOCOL_HEADER}")
endif()

add_library(vibed-liquid-glass MODULE
    src/liquidglasseffect.cpp
    src/main.cpp
    ${LIQUID_GLASS_GENERATED_SOURCES}
)

target_include_directories(vibed-liquid-glass PRIVATE "${CMAKE_CURRENT_BINARY_DIR}")

target_link_libraries(vibed-liquid-glass PRIVATE
    Qt6::Core
    Qt6::Gui
    Qt6::Widgets
    Qt6::DBus
    KF6::ConfigCore
    KF6::CoreAddons
    KF6::WindowSystem
    KWin::kwin
    epoxy::epoxy
)

install(TARGETS vibed-liquid-glass DESTINATION ${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins)
install(FILES metadata.json DESTINATION ${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins/vibed-liquid-glass)
install(DIRECTORY shaders/ DESTINATION ${KDE_INSTALL_DATADIR}/kwin/effects/vibed-liquid-glass/shaders)

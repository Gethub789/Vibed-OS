cmake_minimum_required(VERSION 3.22)
project(kwin_effect_liquidglass VERSION 0.1.0 LANGUAGES CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})

include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

find_package(Qt6 6.7 REQUIRED COMPONENTS Core Gui DBus OpenGL)
find_package(KF6 6.10 REQUIRED COMPONENTS Config CoreAddons WindowSystem I18n)
find_package(KWin REQUIRED)
find_package(epoxy REQUIRED)

add_library(liquidglass MODULE
    src/liquidglasseffect.cpp
    src/main.cpp
)

target_link_libraries(liquidglass PRIVATE
    Qt6::Core
    Qt6::Gui
    Qt6::DBus
    KF6::ConfigCore
    KF6::CoreAddons
    KF6::WindowSystem
    KWin::kwin
    epoxy::epoxy
)

install(TARGETS liquidglass DESTINATION ${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins)
install(FILES metadata.json DESTINATION ${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins/liquidglass)
install(DIRECTORY shaders/ DESTINATION ${KDE_INSTALL_DATADIR}/kwin/effects/liquidglass/shaders)

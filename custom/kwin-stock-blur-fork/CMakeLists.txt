cmake_minimum_required(VERSION 3.22)
project(vibed_kwin_stock_blur_fork VERSION 0.1.0 LANGUAGES C CXX)

set(CMAKE_CXX_STANDARD 20)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
set(CMAKE_AUTOMOC ON)

find_package(ECM 6.0 REQUIRED NO_MODULE)
set(CMAKE_MODULE_PATH ${ECM_MODULE_PATH})

include(KDEInstallDirs)
include(KDECMakeSettings)
include(KDECompilerSettings NO_POLICY_SCOPE)

find_package(Qt6 6.7 REQUIRED COMPONENTS Core Gui Widgets DBus OpenGL)
find_package(KF6 6.10 REQUIRED COMPONENTS Config CoreAddons)
find_package(KDecoration3 REQUIRED)
find_package(KWin REQUIRED)

kconfig_add_kcfg_files(BLUR_SOURCES blurconfig.kcfgc)

add_library(vibed-stock-blur MODULE
    blur.cpp
    blur.qrc
    main.cpp
    ${BLUR_SOURCES}
)

target_link_libraries(vibed-stock-blur PRIVATE
    KWin::kwin
    KF6::ConfigGui
    KF6::CoreAddons
    KDecoration3::KDecoration
)

install(TARGETS vibed-stock-blur DESTINATION ${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins)
install(FILES metadata.json DESTINATION ${KDE_INSTALL_PLUGINDIR}/kwin/effects/plugins/vibed-stock-blur)

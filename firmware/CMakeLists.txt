# The following five lines of boilerplate have to be in your project's
# CMakeLists in this exact order for cmake to work correctly
cmake_minimum_required(VERSION 3.16)

set(PROJECT_VER "1.3.5")
add_definitions(-DFIRMWARE_VERSION=\"${PROJECT_VER}\")

# Add this line to disable the specific warning
add_compile_options(-Wno-missing-field-initializers)

# The deployment's public OTA origin is supplied at build time. Keep this as
# an overlay so personal/server-specific addresses never land in source.
set(SDKCONFIG_DEFAULTS "${CMAKE_CURRENT_LIST_DIR}/sdkconfig.defaults")
if(DEFINED ENV{XIAOZHI_PUBLIC_OTA_BASE_URL} AND
   NOT "$ENV{XIAOZHI_PUBLIC_OTA_BASE_URL}" STREQUAL "")
    set(DOTTY_OTA_BASE_URL "$ENV{XIAOZHI_PUBLIC_OTA_BASE_URL}")
    string(STRIP "${DOTTY_OTA_BASE_URL}" DOTTY_OTA_BASE_URL)
    string(REGEX REPLACE "/+$" "" DOTTY_OTA_BASE_URL "${DOTTY_OTA_BASE_URL}")
    if(NOT DOTTY_OTA_BASE_URL MATCHES "^https?://[^/?#; ]+$")
        message(FATAL_ERROR
            "XIAOZHI_PUBLIC_OTA_BASE_URL must be an HTTP(S) origin without a path")
    endif()

    set(DOTTY_OTA_URL "${DOTTY_OTA_BASE_URL}/xiaozhi/ota/")
    set(DOTTY_OTA_DEFAULTS "${CMAKE_BINARY_DIR}/sdkconfig.ota.defaults")
    file(WRITE "${DOTTY_OTA_DEFAULTS}" "CONFIG_OTA_URL=\"${DOTTY_OTA_URL}\"\n")
    list(APPEND SDKCONFIG_DEFAULTS "${DOTTY_OTA_DEFAULTS}")

    # Defaults do not replace an existing sdkconfig. Keep incremental builds
    # in sync when the deployment origin changes.
    if(DEFINED SDKCONFIG)
        set(DOTTY_SDKCONFIG "${SDKCONFIG}")
    else()
        set(DOTTY_SDKCONFIG "${CMAKE_CURRENT_LIST_DIR}/sdkconfig")
    endif()
    if(EXISTS "${DOTTY_SDKCONFIG}")
        file(READ "${DOTTY_SDKCONFIG}" DOTTY_SDKCONFIG_CONTENT)
        if(DOTTY_SDKCONFIG_CONTENT MATCHES "CONFIG_OTA_URL=\"[^\"]*\"")
            string(REGEX REPLACE
                "CONFIG_OTA_URL=\"[^\"]*\""
                "CONFIG_OTA_URL=\"${DOTTY_OTA_URL}\""
                DOTTY_SDKCONFIG_CONTENT "${DOTTY_SDKCONFIG_CONTENT}")
        else()
            string(APPEND DOTTY_SDKCONFIG_CONTENT
                "\nCONFIG_OTA_URL=\"${DOTTY_OTA_URL}\"\n")
        endif()
        file(WRITE "${DOTTY_SDKCONFIG}" "${DOTTY_SDKCONFIG_CONTENT}")
    endif()
    message(STATUS "Dotty OTA endpoint: ${DOTTY_OTA_URL}")
endif()

include($ENV{IDF_PATH}/tools/cmake/project.cmake)
project(stack-chan)

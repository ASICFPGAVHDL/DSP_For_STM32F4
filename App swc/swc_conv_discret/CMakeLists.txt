# Set the minimum version of CMake that can be used
cmake_minimum_required(VERSION 3.20)

# Enable compile command to ease indexing with e.g. clangd
set(CMAKE_EXPORT_COMPILE_COMMANDS TRUE)
set(CMAKE_C_COMPILER_FORCED TRUE)
set(CMAKE_CXX_COMPILER_FORCED TRUE)

# Set target definition variables required by the toolchain file
include(${CMAKE_CURRENT_SOURCE_DIR}/cmake/target.cmake)

# Set the toolchain file for cross-compilation
include(${CMAKE_CURRENT_SOURCE_DIR}/cmake/gcc-arm-none-eabi.cmake)

# Project definition
project(swc_conv_discret)

# Enable CMake support for ASM and C/CPP languages
enable_language(C CXX ASM)

set(PROJECT_NAME swc_conv_discret)

# Create an executable object type
add_executable(${PROJECT_NAME}
  Src/signals/signals.c
  Src/SwcConvoDiscret/swcConv1D.cpp
  Src/swcDft/swcDft.c
  Src/rte/rte_swcDft.h
  Src/swcTim1/swcTim1.h)

# Include additional CMake files for flags, components, and files
include(${CMAKE_CURRENT_SOURCE_DIR}/cmake/flags.cmake)
include(${CMAKE_CURRENT_SOURCE_DIR}/cmake/components.cmake)
include(${CMAKE_CURRENT_SOURCE_DIR}/cmake/files.cmake)

# Add sources to executable/library
target_sources(${PROJECT_NAME} PRIVATE
  # User defined sources
)

# Add include directories
target_include_directories(${PROJECT_NAME} PRIVATE
  # User defined include directories
    "${CMAKE_CURRENT_SOURCE_DIR}/../CMSIS/Include"
    "${CMAKE_CURRENT_SOURCE_DIR}/../CMSIS/Device/ST/STM32F4xx/Include"
    "${CMAKE_CURRENT_SOURCE_DIR}/../CMSIS/DSP/Include"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/signals"    
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/SwcConvoDiscret"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/uartswc"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/swcDft"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/rte"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/swcTim1"
)

# Compiler options
target_compile_options(${PROJECT_NAME} PRIVATE
  # User defined compiler options
  
)

# Add additional defined symbols
target_compile_definitions(${PROJECT_NAME} PRIVATE
  # Add additional defined symbols here
    STM32F411xE
    ARM_MATH_CM4
    __FPU_PRESENT
)

# Linker options
target_link_options(${PROJECT_NAME} PRIVATE 
  # User defined linker options
)

# Add additional linker search directories
target_link_directories(${PROJECT_NAME} PRIVATE
  # Add additional linker search directories here
)

# Add additional linker libraries
target_link_libraries(${PROJECT_NAME} PRIVATE
  # Add additional linker libraries here
)

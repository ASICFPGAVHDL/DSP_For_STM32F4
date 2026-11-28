# Add sources to executable/library
target_sources(${PROJECT_NAME} PRIVATE
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/syscall.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/sysmem.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/Ostask.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/uartswc/uart.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/SwcConvoDiscret/swcConv1D.cpp"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/signals/signals.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/swcDft/swcDft.c"

    "${CMAKE_CURRENT_SOURCE_DIR}/Src/swcTim1/swcTim1.c"
    "${CMAKE_CURRENT_SOURCE_DIR}/Src/startup_stm32f411xx.S"
)

configure_file("${CMAKE_CURRENT_SOURCE_DIR}/stm32f411xe_flash.ld" "${CMAKE_CURRENT_BINARY_DIR}" COPYONLY)

set_target_properties(${PROJECT_NAME} PROPERTIES LINK_DEPENDS "${CMAKE_CURRENT_BINARY_DIR}/stm32f411xe_flash.ld")

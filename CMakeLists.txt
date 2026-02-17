cmake_minimum_required(VERSION 3.20)
project(Rosetta C)
set(CMAKE_C_STANDARD 11)

# logic to configure a static Python interpreter and freeze Python modules
include(${CMAKE_SOURCE_DIR}/cmake/Python.cmake)

# -- Rosetta static library --

add_library(rosetta STATIC
    src/rosetta/rosetta.c
)
# configure static Python before linking
add_dependencies(rosetta provision_python)
target_include_directories(rosetta PUBLIC ${CMAKE_SOURCE_DIR}/include)
target_include_directories(rosetta PRIVATE ${PYTHON_INCLUDE_DIRS})
target_link_options(rosetta PRIVATE -Wl,--export-dynamic)
target_link_libraries(rosetta PRIVATE ${PYTHON_LIB} pthread dl util m)

# -- Example Dispatch executable --

add_executable(dispatch
    src/examples/dispatch.c
)
target_link_libraries(dispatch PRIVATE rosetta)
target_link_options(dispatch PRIVATE -Wl,--export-dynamic)

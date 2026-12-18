cmake_minimum_required(VERSION 3.24)
project(ijson_pyodide LANGUAGES C)
include(FetchContent)

if(NOT EMSCRIPTEN OR NOT EMSCRIPTEN_VERSION VERSION_EQUAL "5.0.3")
  message(FATAL_ERROR "Use Emscripten 5.0.3 for PyEmscripten 2026.0 (found ${CMAKE_SYSTEM_NAME} ${EMSCRIPTEN_VERSION})")
endif()

FetchContent_Declare(ijson
  URL https://files.pythonhosted.org/packages/75/61/4066af787ed25bfca02c3edd2d7fd489b1b5ca27b54b400b187e5f2865e7/ijson-3.6.0.tar.gz
  URL_HASH SHA256=ec8f9265524e724905ecf00bdd061c374baaa8d5045ef50425695fb06efb45f5)
# Use the cextern/yajl submodule from ijson v3.6.0, skipping its standalone build.
FetchContent_Declare(yajl
  URL https://codeload.github.com/rtobar/yajl/tar.gz/dd88e2ea2fc3f045722f6fee362af2643b5394f5
  URL_HASH SHA256=071d41d073c1485a37e90e41aa8917e541861b9243911d4d8ac68394ee938f07
  SOURCE_SUBDIR src/api)
FetchContent_Declare(xbuildenv
  URL https://github.com/pyodide/pyodide/releases/download/314.0.8/xbuildenv-314.0.8.tar.gz
  URL_HASH SHA256=ba3ca1187b13dbb5d1210aa8c0ce10720ace512d64b174ef6432ce12983f9c37)
FetchContent_MakeAvailable(ijson yajl xbuildenv)

# Match the public header layout expected by ijson's embedded YAJL build.
file(COPY "${yajl_SOURCE_DIR}/src/api/" DESTINATION "${CMAKE_CURRENT_BINARY_DIR}/include/yajl"
  FILES_MATCHING PATTERN "*.h")
file(GLOB bindings "${ijson_SOURCE_DIR}/src/ijson/backends/ext/_yajl2/*.c")
add_executable(_yajl2 ${bindings}
  "${yajl_SOURCE_DIR}/src/yajl.c"
  "${yajl_SOURCE_DIR}/src/yajl_alloc.c"
  "${yajl_SOURCE_DIR}/src/yajl_buf.c"
  "${yajl_SOURCE_DIR}/src/yajl_encode.c"
  "${yajl_SOURCE_DIR}/src/yajl_lex.c"
  "${yajl_SOURCE_DIR}/src/yajl_parser.c")
target_include_directories(_yajl2 PRIVATE
  "${CMAKE_CURRENT_BINARY_DIR}/include"
  "${xbuildenv_SOURCE_DIR}/pyodide-root/cpython/installs/python-3.14.2/include/python3.14")
target_compile_options(_yajl2 PRIVATE -O2 -fPIC -fvisibility=hidden
  -fwasm-exceptions -sSUPPORT_LONGJMP=wasm "-ffile-prefix-map=${CMAKE_CURRENT_SOURCE_DIR}=.")
target_link_options(_yajl2 PRIVATE -O2 -fwasm-exceptions -sSUPPORT_LONGJMP=wasm
  -sSIDE_MODULE=2 -sEXPORTED_FUNCTIONS=_PyInit__yajl2)
set_target_properties(_yajl2 PROPERTIES SUFFIX ".cpython-314-wasm32-emscripten.so")

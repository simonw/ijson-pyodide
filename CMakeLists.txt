cmake_minimum_required(VERSION 3.24)
project(ijson_pyodide LANGUAGES C)
include(FetchContent)

if(PYTHON_VERSION STREQUAL "3.13")
  set(PYODIDE_VERSION 0.29.5)
  set(REQUIRED_EMSCRIPTEN 4.0.9)
  set(XBUILDENV_SHA256 8dbc758ce1f41af7f972ed7ad55a72160364bcc73ab239005607de16a219fdae)
elseif(PYTHON_VERSION STREQUAL "3.14")
  set(PYODIDE_VERSION 314.0.8)
  set(REQUIRED_EMSCRIPTEN 5.0.3)
  set(XBUILDENV_SHA256 ba3ca1187b13dbb5d1210aa8c0ce10720ace512d64b174ef6432ce12983f9c37)
elseif(PYTHON_VERSION STREQUAL "3.15")
  set(PYODIDE_VERSION 315.0.0a3)
  set(REQUIRED_EMSCRIPTEN 6.0.5)
  set(XBUILDENV_SHA256 f7e35337e2f01e45d0386fdeff1dca0190f8b9075dc7dc9cd94289a750d20cf1)
else()
  message(FATAL_ERROR "Use Python 3.13, 3.14 or 3.15 to build a wheel")
endif()

if(NOT EMSCRIPTEN OR NOT EMSCRIPTEN_VERSION VERSION_EQUAL REQUIRED_EMSCRIPTEN)
  message(FATAL_ERROR "Python ${PYTHON_VERSION} needs Emscripten ${REQUIRED_EMSCRIPTEN} (found ${CMAKE_SYSTEM_NAME} ${EMSCRIPTEN_VERSION})")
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
  URL https://github.com/pyodide/pyodide/releases/download/${PYODIDE_VERSION}/xbuildenv-${PYODIDE_VERSION}.tar.gz
  URL_HASH SHA256=${XBUILDENV_SHA256})
FetchContent_MakeAvailable(ijson yajl xbuildenv)

file(GLOB python_include "${xbuildenv_SOURCE_DIR}/pyodide-root/cpython/installs/python-*/include/python${PYTHON_VERSION}")
if(NOT EXISTS "${python_include}/Python.h")
  message(FATAL_ERROR "Missing Python ${PYTHON_VERSION} headers in Pyodide ${PYODIDE_VERSION}")
endif()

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
  "${python_include}")
target_compile_options(_yajl2 PRIVATE -O2 -fPIC -fvisibility=hidden
  -fwasm-exceptions -sSUPPORT_LONGJMP=wasm "-ffile-prefix-map=${CMAKE_CURRENT_SOURCE_DIR}=.")
target_link_options(_yajl2 PRIVATE -O2 -fwasm-exceptions -sSUPPORT_LONGJMP=wasm
  -sSIDE_MODULE=2 -sEXPORTED_FUNCTIONS=_PyInit__yajl2)
set_target_properties(_yajl2 PROPERTIES SUFFIX ".so")

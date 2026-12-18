# ijson-pyodide

[![PyPI](https://img.shields.io/pypi/v/ijson-pyodide.svg)](https://pypi.org/project/ijson-pyodide/)
[![Changelog](https://img.shields.io/github/v/release/simonw/ijson-pyodide?include_prereleases&label=changelog)](https://github.com/simonw/ijson-pyodide/releases)
[![Tests](https://github.com/simonw/ijson-pyodide/actions/workflows/publish.yml/badge.svg)](https://github.com/simonw/ijson-pyodide/actions/workflows/publish.yml)
[![License](https://img.shields.io/badge/license-BSD--3--Clause%20%26%20ISC-blue.svg)](https://github.com/simonw/ijson-pyodide/blob/main/LICENSE.txt)

[ijson](https://github.com/ICRAR/ijson) is a streaming JSON parser. This wheel bundles its `yajl2_c` extension and [YAJL](https://github.com/rtobar/yajl) in a single WebAssembly module for [Pyodide](https://pyodide.org/) 314.0.8 (CPython 3.14, PyEmscripten 2026.0).

## Install in Pyodide

With `micropip` loaded in Pyodide, install [`ijson-pyodide` from PyPI](https://pypi.org/project/ijson-pyodide/) and import it as `ijson`.

```python
import micropip

await micropip.install("ijson-pyodide")

import ijson

assert ijson.backend_name == "yajl2_c"
data = b'{"rows":[{"id":1},{"id":2}]}'
print(list(ijson.items(data, "rows.item.id")))  # [1, 2]
```

For native Python, install [`ijson`](https://pypi.org/project/ijson/). Both distributions provide the same `ijson` module. If your project supports both runtimes, use environment markers in `pyproject.toml` to select the right package.

```toml
dependencies = [
    "ijson; sys_platform != 'emscripten'",
    "ijson-pyodide; sys_platform == 'emscripten'",
]
```

## Try an unreleased build

Download the `wheel` artifact from a [successful GitHub Actions run](https://github.com/simonw/ijson-pyodide/actions/workflows/publish.yml), unzip it and serve the `.whl` file alongside your app. Pass its full URL to `micropip.install()` in place of the package name. For a wheel in the Pyodide filesystem, use a URL beginning with `emfs:/` and the full filename.

## Build and test

Use uv, CMake 3.24 or newer, Make, Node.js 24 and Emscripten 5.0.3. On macOS or Linux, set up Emscripten from the repository root with these commands.

```sh
git clone --depth 1 --branch 5.0.3 https://github.com/emscripten-core/emsdk.git .emsdk
uv run --no-project --python 3.14 .emsdk/emsdk.py install 5.0.3
uv run --no-project --python 3.14 .emsdk/emsdk.py activate 5.0.3
source .emsdk/emsdk_env.sh
```

Build the wheel in `dist/` and test it in a fresh Pyodide runtime.

```sh
uv build --wheel --python 3.14
npm ci --ignore-scripts
npm test
```

CMake verifies the SHA-256 hashes of the ijson source distribution, its pinned YAJL revision and the Pyodide headers. Hatchling packages the upstream Python files and compiled extension with the original license notices in `LICENSE.txt`.

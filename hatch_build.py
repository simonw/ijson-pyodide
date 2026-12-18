"""Compile and package the WebAssembly extension with the upstream Python API."""

import json
import os
import subprocess
import sys
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class PyodideWheel(BuildHookInterface):
    def initialize(self, version, build_data):
        root = Path(self.root)
        python = f"{sys.version_info.major}.{sys.version_info.minor}"
        digits = python.replace(".", "")
        build = root / "build" / f"cp{digits}"
        jobs = os.environ.get("CMAKE_BUILD_PARALLEL_LEVEL", "8")
        subprocess.run(
            [
                "emcmake", "cmake", "-S", root, "-B", build,
                "-DCMAKE_BUILD_TYPE=Release", f"-DPYTHON_VERSION={python}",
            ],
            check=True,
        )
        subprocess.run(
            ["cmake", "--build", build, "--parallel", jobs, "--target", "_yajl2"],
            check=True,
        )
        # Use the ABI advertised by the same Pyodide runtime that supplied Python.h.
        lock = build / "_deps/xbuildenv-src/pyodide-root/dist/pyodide-lock.json"
        info = json.loads(lock.read_text())["info"]
        if not info["python"].startswith(python + ".") or info["arch"] != "wasm32":
            raise ValueError(f"Unexpected Pyodide build for Python {python}: {info}")
        build_data["pure_python"] = False
        build_data["tag"] = f"cp{digits}-cp{digits}-pyemscripten_{info['abi_version']}_wasm32"
        package = build / "_deps" / "ijson-src" / "src" / "ijson"
        files = {
            str(path): str(path.relative_to(package.parent))
            for path in package.rglob("*.py")
        }
        extension = f"_yajl2.cpython-{digits}-wasm32-emscripten.so"
        files[str(build / "_yajl2.so")] = f"ijson/backends/{extension}"
        build_data["force_include"] = files

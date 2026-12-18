"""Compile and package the WebAssembly extension with the upstream Python API."""

import os
import subprocess
from pathlib import Path

from hatchling.builders.hooks.plugin.interface import BuildHookInterface


class PyodideWheel(BuildHookInterface):
    def initialize(self, version, build_data):
        root = Path(self.root)
        build = root / "build"
        jobs = os.environ.get("CMAKE_BUILD_PARALLEL_LEVEL", "8")
        subprocess.run(
            ["emcmake", "cmake", "-S", root, "-B", build, "-DCMAKE_BUILD_TYPE=Release"],
            check=True,
        )
        subprocess.run(
            ["cmake", "--build", build, "--parallel", jobs, "--target", "_yajl2"],
            check=True,
        )
        build_data["pure_python"] = False
        build_data["tag"] = "cp314-cp314-pyemscripten_2026_0_wasm32"
        package = build / "_deps" / "ijson-src" / "src" / "ijson"
        files = {
            str(path): str(path.relative_to(package.parent))
            for path in package.rglob("*.py")
        }
        extension = "_yajl2.cpython-314-wasm32-emscripten.so"
        files[str(build / extension)] = f"ijson/backends/{extension}"
        build_data["force_include"] = files

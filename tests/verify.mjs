import { readFile, readdir } from "node:fs/promises";
import { basename } from "node:path";

async function copyTests(py, source, target) {
  py.FS.mkdir(target);
  for (const entry of await readdir(source, { withFileTypes: true })) {
    const src = source + "/" + entry.name;
    const dest = target + "/" + entry.name;
    if (entry.isDirectory()) {
      await copyTests(py, src, dest);
    } else if (entry.name.endsWith(".py")) {
      py.FS.writeFile(dest, await readFile(src));
    }
  }
}

async function verify(wheel) {
  const match = basename(wheel).match(/-(cp\d+)-\1-pyemscripten_\d+_\d+_wasm32\.whl$/);
  if (!match) throw new Error(`Unexpected wheel filename: ${wheel}`);

  // The cross-build archive includes a matching Pyodide runtime and package lock.
  const deps = `build/${match[1]}/_deps`;
  const { loadPyodide } = await import(`../${deps}/xbuildenv-src/pyodide-root/dist/pyodide.mjs`);
  const py = await loadPyodide();
  console.log("Pyodide", py.version, "on", process.version);
  await py.loadPackage("micropip");
  const path = "/tmp/" + basename(wheel);
  py.FS.writeFile(path, await readFile(wheel));
  py.globals.set("wheel_uri", "emfs:" + path);
  await py.runPythonAsync(`
import micropip
from importlib.metadata import version
await micropip.install(wheel_uri)
import ijson
from ijson.backends import _yajl2
print("ijson-pyodide", version("ijson-pyodide"), ijson.backend_name, _yajl2.__file__)
assert ijson.backend_name == "yajl2_c"
assert ijson.__version__ == version("ijson-pyodide").split(".post")[0]
assert list(ijson.items(b'{"rows":[{"id":1},{"id":2}]}', "rows.item.id")) == [1, 2]
assert list(ijson.items(b'/* a */ [1,2] [3]', "item", multiple_values=True,
                        allow_comments=True, buf_size=1)) == [1, 2, 3]
`);

  // Copy only the tests, so imports use the installed wheel.
  await copyTests(py, deps + "/ijson-src/tests", "tests");
  await py.loadPackage("pytest");
  await py.runPythonAsync(`
import pytest
# The CLI tests spawn subprocesses and the threaded tests start OS threads.
status = pytest.main([
    "-q", "-rs", "-k", "not threaded", "-o", "markers=pull_only", "--capture=sys",
    "--ignore=tests/test_dump.py", "--ignore=tests/test_benchmark.py", "tests",
])
if status != pytest.ExitCode.OK:
    raise AssertionError(f"Upstream tests failed with exit code {status}")
`);
}

try {
  if (process.argv.length < 3) throw new Error("Pass a wheel to node tests/verify.mjs");
  for (const wheel of process.argv.slice(2)) await verify(wheel);
} catch (error) {
  console.error(error.stack ?? error);
  process.exitCode = 1;
}

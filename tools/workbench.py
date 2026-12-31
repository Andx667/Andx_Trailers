"""Talk to a running Arma Reforger Workbench (NET API, 127.0.0.1:5798) or start it with this addon.

  python tools/workbench.py start            start Workbench with addon.gproj and wait until it answers
  python tools/workbench.py status           is it running, do the scripts compile
  python tools/workbench.py validate         list script errors and warnings
  python tools/workbench.py import           register and build textures, materials, models, animations, prefabs; or only: import .xob .et
  python tools/workbench.py check            before publishing: is every model and texture built; check package: is it all in the package Workbench has made
  python tools/workbench.py reload           compile the scripts again after a change
  python tools/workbench.py tool <cmd> [arg] call a function of Andx_TrailersNetApi.c
  python tools/workbench.py core <cmd> [arg] call a function of Andx_CoreNetApi.c in Andx Core
  python tools/workbench.py log              errors and warnings of the newest Workbench log
"""
import json
import os
import re
import shutil
import socket
import struct
import subprocess
import sys
import time
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ROOT = REPO / "addon"
TOOLS = Path(os.environ.get("REFORGER_TOOLS", r"C:\Program Files (x86)\Steam\steamapps\common\Arma Reforger Tools"))
EXE = TOOLS / "Workbench" / "ArmaReforgerWorkbenchSteamDiag.exe"
GAME = Path(os.environ.get("REFORGER_GAME", TOOLS.parent / "Arma Reforger"))
MODS = Path(os.environ.get("REFORGER_MODS", Path.home() / "Documents" / "My Games" / "ArmaReforger" / "addons"))      # where the game keeps Workshop mods: Bundeswehr Mod is a dependency
CORE = Path(os.environ.get("ANDX_CORE", REPO.parent / "Andx_Core"))      # working copy of Andx Core, the shared base of the vehicle mods: a dependency
PROFILE = Path(os.environ.get("REFORGER_PROFILE", Path.home() / "Documents" / "My Games" / "ArmaReforgerWorkbench_Trailers"))
ADDRESS = ("127.0.0.1", 5798)


def call(func, timeout=600, **params):
    def pack(text):
        raw = text.encode("utf-8")
        return struct.pack("<I", len(raw)) + raw

    try:
        connection = socket.create_connection(ADDRESS, timeout=5)
    except ConnectionRefusedError:
        raise ConnectionError("Workbench is not running or its Net API is off (tools/workbench.py start)") from None
    with connection as s:
        s.settimeout(timeout)
        s.sendall(struct.pack("<I", 1) + pack("Andx_Trailers_tools") + pack("JsonRPC") + pack(json.dumps({"APIFunc": func, **params})))

        def read(n):
            data = b""
            while len(data) < n:
                chunk = s.recv(n - len(data))
                if not chunk:
                    raise ConnectionError("Workbench closed the connection")
                data += chunk
            return data

        text = lambda: read(struct.unpack("<I", read(4))[0]).decode("utf-8")
        code, payload = text(), text()
    return code, json.loads(payload) if payload.strip() else {}


def tool(cmd, arg="", timeout=600, api="Andx_TrailersTool"):
    """Call a function of addon/Scripts/WorkbenchGame/Andx_Trailers/Andx_TrailersNetApi.c inside Workbench. api="Andx_CoreTool": one of Andx_CoreNetApi.c in Andx Core"""
    code, r = call(api, timeout, Cmd=cmd, Arg=arg)
    return r.get("Result", code) if code == "Ok" else f"{code}: {r}"


def status():
    try:
        return call("IsWorkbenchRunning", 10)
    except OSError as e:
        return "not reachable", {"error": str(e)}


def start(wait=900):
    if status()[0] != "Ok":
        PROFILE.mkdir(parents=True, exist_ok=True)      # Workbench stores its window layout in the settings file: give it a copy
        settings = Path(shutil.copy(REPO / "tools" / "workbench.ini", PROFILE / "Andx_Trailers_workbench.ini"))
        subprocess.Popen([str(EXE), "-gproj", str(ROOT / "addon.gproj"), "-addonsDir", f"{GAME / 'addons'},{MODS},{CORE},{REPO}", "-noThrow",
                          "-forcesettings", str(settings), "-profile", str(PROFILE)],      # own settings file: only switches the NET API on
                         cwd=EXE.parent, creationflags=0x01000208, close_fds=True)      # detached, survives this script
    end = time.time() + wait
    while time.time() < end:
        code, r = status()
        if code == "Ok" and r.get("IsRunning"):
            return code, r
        time.sleep(5)
    sys.exit("Workbench did not answer in time")


def newest_log():
    logs = sorted(PROFILE.glob("logs/*/console.log"), key=lambda f: f.stat().st_mtime)
    return logs[-1] if logs else None


ORDER = (".edds", ".emat", ".xob", ".siga", ".pap", ".asi", ".conf", ".et")


def import_all(kinds=ORDER):
    """Build every resource with a meta file, one type after the other, and show what the log says."""
    metas = [f for f in ROOT.rglob("*.meta") if ".git" not in f.parts and "site" not in f.parts]
    bad = 0
    kinds = [{".fbx": ".xob", ".tif": ".edds"}.get(k, k) for k in kinds]      # source types are accepted as well
    if set(kinds) - set(ORDER):
        sys.exit(f"unknown type {' '.join(set(kinds) - set(ORDER))}, use {' '.join(ORDER)}")
    for kind in kinds:
        files, sources = [], []
        for m in sorted(f for f in metas if f.with_suffix("").suffix == kind):
            source = re.search(r'SourceFile "([^"]+)"', m.read_text(encoding="utf-8"))
            files.append(m.with_suffix("").relative_to(ROOT).as_posix())
            sources.append((m.parent / source.group(1)).relative_to(ROOT).as_posix() if source else files[-1])
        if not files:
            continue
        log = newest_log()
        start = log.stat().st_size
        answer = tool("rebuild", "|".join(sources))
        print(f"{kind}: {len(files)} files", answer, flush=True)
        if answer != "ok":
            return bad + 1
        text, end = "", time.time() + 1800
        while time.time() < end:
            with log.open("rb") as h:
                h.seek(start)
                text = h.read().decode("utf-8", "replace")
            if "ResourceBuildTaskSerial took" in text or "ResourceBuildTaskParallel took" in text:
                break
            time.sleep(1)
        else:
            print("   not finished after 30 minutes", flush=True)
            return bad + 1
        problems = [x[:260] for x in text.splitlines() if re.search(r"\((E|W)\)|[Ff]ailed", x)]
        bad += len(problems)
        print("\n".join(dict.fromkeys(problems)), flush=True)
        if kind in (".edds", ".xob"):
            missing = [f for f in files if not (ROOT / f).exists()]
            bad += len(missing)
            print(f"   built {len(files) - len(missing)} of {len(files)}", *missing[:10], flush=True)
    return bad


def check(package=False):
    """Git holds no built models and textures, and Workbench publishes without them and reports success. Returns False if something is missing, empty or older than its source."""
    size, count, faults = 0, 0, []
    for m in sorted(f for f in ROOT.rglob("*.meta") if f.with_suffix("").suffix in (".xob", ".edds")):
        built, source = m.with_suffix(""), re.search(r'SourceFile "([^"]+)"', m.read_text(encoding="utf-8"))
        source = m.parent / source.group(1) if source else None
        count += 1
        if not built.exists() or not built.stat().st_size:
            faults.append(f"not built: {built.relative_to(ROOT).as_posix()}")
            continue
        size += built.stat().st_size
        if source and source.exists() and source.stat().st_mtime > built.stat().st_mtime:
            faults.append(f"older than its source: {built.relative_to(ROOT).as_posix()}")
    print(f"{count - sum(f.startswith('not') for f in faults)} of {count} models and textures built, {size / 1e6:.0f} MB")
    if not count:
        faults.append("no models or textures found")
    todo = "Run: python tools/workbench.py start, then import"
    if package and not faults:
        todo = "Publish again, so that Workbench makes a new package"
        guid = re.search(r'GUID "([0-9A-F]{16})"', (ROOT / "addon.gproj").read_text(encoding="utf-8")).group(1)
        pak = Path(os.environ["LOCALAPPDATA"]) / "Temp" / "Arma Reforger Workbench" / "Publishing" / guid / "data.pak"
        if not pak.exists():
            faults.append("no package yet: Workbench makes it when publishing")
        else:
            made = pak.stat()
            print(f"package {made.st_size / 1e6:.0f} MB, made {time.strftime('%Y-%m-%d %H:%M', time.localtime(made.st_mtime))}")
            if made.st_size < size / 2:
                faults.append("the package is far smaller than the models and textures")
            if any(f.stat().st_mtime > made.st_mtime for k in ("*.xob", "*.edds") for f in ROOT.rglob(k)):
                faults.append("the package is older than the models and textures")
    print("\n".join(faults[:10] + [f"... and {len(faults) - 10} more"] * (len(faults) > 10)))
    print(f"DO NOT PUBLISH. {todo}" if faults and not (package and todo.startswith("Publish")) else f"WRONG PACKAGE. {todo}" if faults else "package complete" if package else "ready to publish")
    return not faults


if __name__ == "__main__":
    sys.excepthook = lambda kind, e, trace: print(f"{kind.__name__}: {e}") if isinstance(e, OSError) else sys.__excepthook__(kind, e, trace)
    cmd = sys.argv[1] if len(sys.argv) > 1 else "status"
    if cmd == "start":
        print(*start())
    elif cmd == "status":
        print(*status())
    elif cmd == "validate":
        code, r = call("ValidateScripts", Configuration=sys.argv[2] if len(sys.argv) > 2 else "PC")
        for kind in ("Errors", "Warnings"):
            for e in r.get(kind, []):
                if kind == "Errors" or e.get("addon") == "Andx_Trailers":
                    print(kind[:-1], e.get("file"), e.get("line"), e.get("error"))
        print(code, "success" if r.get("Success") else "failed")
        sys.exit(not r.get("Success"))
    elif cmd == "import":
        sys.exit(import_all(sys.argv[2:] or ORDER) > 0)
    elif cmd == "check":
        sys.exit(not check("package" in sys.argv[2:]))
    elif cmd == "reload":
        print(*call("ReloadScripts"))
    elif cmd == "tool":
        print(tool(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else ""))
    elif cmd == "core":
        print(tool(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "", api="Andx_CoreTool"))
    elif cmd == "log":
        log = newest_log()
        print(log)
        if log:
            print("\n".join(x[:300] for x in log.read_text(errors="replace").splitlines() if re.search(r"\((E|W)\)|error", x, re.I))[-15000:])
    else:
        sys.exit(__doc__)

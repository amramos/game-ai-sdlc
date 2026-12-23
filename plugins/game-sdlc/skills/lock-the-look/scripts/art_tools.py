#!/usr/bin/env python3
"""Which art tools the person at this computer prefers, and which ones are already here.

Reads only: installs, starts and signs in to nothing. Standard library only. It prints

- the person's saved preferences, or where they would be saved;
- the programs found that can make pictures, 3D models or materials;
- ComfyUI: running, installed but stopped, or absent; the graphics card, the generate-local-art model
  profile it can run, and which of that profile's model files are missing;
- image-service API keys that are set (names only, never values).

Services connected to the agent itself can't be seen from a script: art-tools.md says where to look.

    python art_tools.py          # for reading
    python art_tools.py --json   # the same, as JSON

Always exits 0: an empty machine is an answer, not an error.
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import sys
import urllib.request

# generate-local-art's model profiles and hardware check, which say which model this machine can run.
_PROFILES_PY = Path(__file__).resolve().parents[2] / "generate-local-art" / "scripts" / "profiles.py"
_spec = importlib.util.spec_from_file_location("comfyui_profiles", _PROFILES_PY)
profiles = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(profiles)

# name -> (commands on PATH, what it makes, what it costs). Being installed doesn't mean being signed in.
_BY_SIGN_IN = "within its plan if signed in with one, billed if signed in with an API key"
PROGRAMS: dict[str, tuple[tuple[str, ...], str, str]] = {
    "Higgsfield": (("higgsfield",), "pictures, video, 3D models", "paid credits"),
    "Codex": (("codex",), "pictures", _BY_SIGN_IN),
    "Antigravity": (("agy",), "pictures", _BY_SIGN_IN),
    "Gemini CLI": (("gemini",), "pictures only if an image extension is set up in it", _BY_SIGN_IN),
    "Blender": (("blender",), "3D models, animation, renders", "free"),
    "MaterialCraft": (("materialcraft-cli", "materialcraft"), "materials", "free"),
    "TextureCraft": (("texturecraft-cli", "texturecraft"), "painted textures", "free"),
}
# Where installers put the ones that don't add themselves to PATH: a folder, and what to look for in it.
_PROGRAM_FILES = Path(os.environ.get("ProgramFiles") or "C:/Program Files")
PLACES: dict[str, list[tuple[Path, str]]] = {
    "Blender": [
        (_PROGRAM_FILES / "Blender Foundation", "Blender */blender.exe"),
        (_PROGRAM_FILES.parent / "Program Files (x86)/Steam/steamapps/common/Blender", "blender.exe"),
        (Path("/Applications"), "Blender*.app/Contents/MacOS/Blender"),
        (Path("/opt"), "blender*/blender"),
    ],
    "MaterialCraft": [(_PROGRAM_FILES / "MaterialCraft", "materialcraft-cli.exe"), (Path("/Applications"), "MaterialCraft.app")],
    "TextureCraft": [(_PROGRAM_FILES / "TextureCraft", "texturecraft-cli.exe"), (Path("/Applications"), "TextureCraft.app")],
}

# Image-service keys. Set but with no tool to use them, they are an option to offer, not to use.
KEYS = {
    "OPENAI_API_KEY": "OpenAI (image models)",
    "GEMINI_API_KEY": "Google Gemini (image models)",
    "GOOGLE_API_KEY": "Google AI (image models)",
    "REPLICATE_API_TOKEN": "Replicate (hosted open models)",
    "FAL_KEY": "fal (hosted open models)",
    "STABILITY_API_KEY": "Stability AI",
}


def comfyui(env: dict[str, str], ping=None, hw: dict | None = None) -> dict:
    """ComfyUI's state: running, installed (stopped) or absent; the model profile this machine's
    hardware suggests (the default one when the hardware is unknown); and that profile's missing files."""
    url = env.get("COMFYUI_URL", "http://127.0.0.1:8188").rstrip("/")
    root = env.get("COMFYUI_ROOT", "")
    running = (ping or _ping)(url + "/system_stats")
    rec = profiles.recommend(hw) if hw is not None else {"gpu": None, "fits": [profiles.DEFAULT], "notes": []}
    info: dict = {"url": url, "root": root or None, "missing_models": [],
                  "profile": rec["fits"][0] if rec["fits"] else None,
                  "also_fits": rec["fits"][1:], "gpu": rec["gpu"], "notes": rec["notes"]}
    root_ok = bool(root) and (Path(root) / "ComfyUI").is_dir()
    if root_ok and info["profile"]:
        info["missing_models"] = profiles.missing(profiles.get(info["profile"]), root)
    if running:
        info["state"] = "running"
    elif root_ok:
        info["state"] = "installed"
    else:
        info["state"] = "absent"
    return info


def preference(env: dict[str, str]) -> dict:
    """The person's saved art tools: one file for all their games, beside their taste profile."""
    override = env.get("GAME_SDLC_TASTE", "").strip()
    shown = override or "~/.game-sdlc"
    try:
        path = Path(shown).expanduser() / "art-tools.md"
        shown = path.as_posix()
        if not path.is_absolute():
            raise ValueError("GAME_SDLC_TASTE has to be a full path, or the file would land in a game's folder")
        text = path.read_text(encoding="utf-8-sig").strip()
        return {"path": shown, "state": "saved" if text else "none", "text": text}
    except FileNotFoundError:
        return {"path": shown, "state": "none", "text": ""}
    except (OSError, ValueError, RuntimeError) as error:  # ValueError covers bad encoding, RuntimeError no home folder
        return {"path": shown, "state": "unusable", "text": "", "error": str(error)}


def _newest(paths: list[Path]) -> Path | None:
    """The highest version, by the numbers in the path."""
    return max(paths, key=lambda path: [int(part) for part in re.findall(r"\d+", str(path))], default=None)


def programs(which=shutil.which, places: dict[str, list[tuple[Path, str]]] | None = None) -> list[dict]:
    found = []
    for name, (commands, makes, cost) in PROGRAMS.items():
        path = next((hit for command in commands if (hit := which(command))), None)
        for folder, pattern in [] if path else (PLACES if places is None else places).get(name, []):
            try:
                newest = _newest([hit for hit in folder.glob(pattern) if hit.is_file() or hit.suffix == ".app"])
            except OSError:
                continue
            if newest:
                path = newest.as_posix()
                break
        if path:
            found.append({"name": name, "path": path, "makes": makes, "cost": cost})
    return found


def keys(env: dict[str, str]) -> list[dict]:
    return [{"name": name, "service": service} for name, service in KEYS.items() if env.get(name, "").strip()]


def inventory(env: dict[str, str] | None = None, which=shutil.which, ping=None, hw: dict | None = None, places=None) -> dict:
    """What's set up. `hw` is profiles.detect()'s result; None means unknown (the default profile)."""
    env = dict(os.environ) if env is None else env
    return {
        "preference": preference(env),
        "programs": programs(which, places),
        "comfyui": comfyui(env, ping, hw),
        "keys": keys(env),
    }


def render(inv: dict) -> str:
    c = inv["comfyui"]
    saved = inv["preference"]
    if saved["state"] == "saved":
        lines = [f"SAVED PREFERENCE ({saved['path']}):", saved["text"], ""]
    elif saved["state"] == "unusable":
        lines = [f"SAVED PREFERENCE: {saved['path']} can't be used ({saved['error']}). Save nothing there; tell the person.", ""]
    else:
        lines = [f"SAVED PREFERENCE: none yet. It would go in {saved['path']}", ""]
    lines.append("FOUND HERE:")
    lines += [f"{p['name']}: {p['makes']}; {p['cost']} ({p['path']})" for p in inv["programs"]]
    if c["state"] == "running":
        lines.append(f"ComfyUI: running at {c['url']}")
    elif c["state"] == "installed":
        lines.append(f"ComfyUI: installed at {c['root']}, not running (generate-local-art starts it)")
    else:
        lines.append("ComfyUI: not found (COMFYUI_ROOT unset or wrong, nothing answering at " + c["url"] + ")")
    if c.get("gpu"):
        g = c["gpu"]
        lines.append(f"  graphics card: {g['name']}, {round(g['vram_mb'] / 1024)} GB video memory")
    if c.get("profile"):
        p = profiles.PROFILES[c["profile"]]
        tag = "" if p["tested"] else ", untested here"
        lines.append(f"  model profile that fits: {c['profile']} ({p['label']}{tag})")
        if c.get("also_fits"):
            lines.append("  also fits: " + ", ".join(c["also_fits"]))
    else:
        lines.append("  model profile that fits: none for this hardware")
    if c["missing_models"]:
        lines.append(f"  missing model files for {c['profile']}: " + ", ".join(c["missing_models"]))
    for note in c.get("notes", []):
        lines.append(f"  note: {note}")
    if inv["keys"]:
        for key in inv["keys"]:
            lines.append(f"API key set: {key['name']} ({key['service']}) - needs a tool to use it; offer, don't wire up")
    lines.append("NOT COVERED: services connected to you. Read the names in your own tool list, deferred tools included.")
    return "\n".join(lines)


def _ping(url: str) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=2) as r:
            return r.status == 200
    except Exception:
        return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--json", action="store_true", help="print JSON instead of lines")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # an old Windows console can't print every name
    inv = inventory(hw=profiles.detect())
    print(json.dumps(inv, indent=2) if args.json else render(inv))
    return 0


if __name__ == "__main__":
    sys.exit(main())

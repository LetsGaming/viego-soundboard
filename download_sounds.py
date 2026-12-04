"""Download the English voice lines and effects from the League of Legends Wiki.

The audio belongs to Riot Games. It is saved on your machine for your own use.
Do not redistribute it.
"""

import json
import re
import sys
import time
import urllib.parse
import urllib.request
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).parent
MANIFEST = ROOT / "sounds_manifest.json"
SOUNDS = ROOT / "sounds"
# The wiki's robots.txt blocks api.php, so files are requested by their direct link.
BASE_URL = "https://wiki.leagueoflegends.com/en-us/images/"
USER_AGENT = "soundboard-setup-script/1.0"
PAUSE_SECONDS = 0.5

_FOLDER = re.compile(r"[a-z_]+(/[a-z_]+)?")
_FILE = re.compile(r"[A-Za-z0-9_]+\.ogg")


@dataclass
class Result:
    saved: int = 0
    skipped: int = 0
    failed: list[str] = field(default_factory=list)


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


def download(manifest, destination: Path, fetch=fetch, pause: float = PAUSE_SECONDS) -> Result:
    for folder, names in manifest.items():
        if not _FOLDER.fullmatch(folder) or not all(_FILE.fullmatch(n) for n in names):
            raise ValueError(f"unsafe manifest entry: {folder}")

    result = Result()
    for folder, names in manifest.items():
        for name in names:
            target = destination / folder / name
            if target.exists():
                result.skipped += 1
                continue
            try:
                data = fetch(BASE_URL + urllib.parse.quote(name))
                if not data.startswith(b"OggS"):
                    raise OSError("response is not an Ogg file")
            except OSError as error:
                print(f"failed: {folder}/{name} ({error})", file=sys.stderr)
                result.failed.append(f"{folder}/{name}")
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            partial = target.with_suffix(".ogg.part")
            partial.write_bytes(data)
            partial.replace(target)
            result.saved += 1
            time.sleep(pause)
    return result


def main() -> int:
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    result = download(manifest, SOUNDS)
    print(f"saved {result.saved}, already present {result.skipped}, failed {len(result.failed)}")
    return 1 if result.failed else 0


if __name__ == "__main__":
    sys.exit(main())

"""
Create (or extend) a pack from sorted bubble images.

Usage:
    python tools/make_pack.py <sorted_folder> <pack_id> --game cf --category bugs --language ja

<sorted_folder> must contain one sub-folder per message, named EXACTLY like the
tracker entry (e.g. "Common butterfly", "Golden stag"), or starting with "_" for
messages to ignore (e.g. "_axe_broke", "_full_pockets"). Put the screenshots of
that message (full game frames, .jpg or .png) inside.

The images in debug/ (one per analysed bubble, created by AC Bug Tracker during a
run) are a perfect source: sort them into the folders and run this script.
"""

import argparse
import json
import sys
from pathlib import Path

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from engine.bug_engine import ReferenceLibrary, fingerprint, locate_bubble  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sorted_folder")
    ap.add_argument("pack_id", help="folder name, e.g. city-folk_en_bugs")
    ap.add_argument("--game", default="cf")
    ap.add_argument("--category", default="bugs")
    ap.add_argument("--language", default="ja")
    ap.add_argument("--name", default="")
    ap.add_argument("--author", default="")
    args = ap.parse_args()

    src = Path(args.sorted_folder)
    pack = ROOT / "packs" / args.pack_id
    refs = pack / "references"
    refs.mkdir(parents=True, exist_ok=True)
    meta_file = pack / "pack.json"
    if not meta_file.exists():
        meta_file.write_text(json.dumps({
            "name": args.name or args.pack_id, "game": args.game, "category": args.category,
            "language": args.language, "version": "1.0", "author": args.author, "description": "",
        }, indent=2, ensure_ascii=False), encoding="utf-8")

    added, skipped = 0, []
    for label_dir in sorted(d for d in src.iterdir() if d.is_dir()):
        for img_path in sorted(label_dir.iterdir()):
            if img_path.suffix.lower() not in (".jpg", ".jpeg", ".png"):
                continue
            frame = cv2.imdecode(np.fromfile(str(img_path), dtype=np.uint8), cv2.IMREAD_COLOR)
            box = locate_bubble(frame) if frame is not None else None
            if not box:
                skipped.append(str(img_path))
                continue
            fp, _ = fingerprint(frame, box)
            ReferenceLibrary.save(refs, label_dir.name, fp, img_path.stem.replace("__", "_"))
            added += 1

    print(f"{added} references added to {pack}")
    if skipped:
        print("No bubble found in:")
        for s in skipped:
            print("  ", s)


if __name__ == "__main__":
    main()

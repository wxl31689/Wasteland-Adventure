"""Check a published ART14 manifest, or assemble it from UE and Blender evidence."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "ArtSource/Blender/Art14"
PACKAGE = ROOT / "Content/BenRenZaiChang/CedarHollow/Art14"
PROOF = ROOT / "Saved/Verification/Art14"
REPORT = ROOT / "Docs/Development/ART14"


def sha(path):
    with path.open("rb") as src:
        return hashlib.file_digest(src, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def require(value, context):
    if not value:
        raise ValueError(context)


def matches(path, expected):
    if sha(path) == expected:
        return True
    if path.suffix.lower() not in {".py", ".md", ".json", ".cpp"}:
        return False
    # Windows autocrlf can change only the line endings on checkout.
    raw = path.read_bytes()
    lf = raw.replace(b"\r\n", b"\n")
    forms = (lf, lf.replace(b"\n", b"\r\n"))
    return raw in forms and any(hashlib.sha256(v).hexdigest() == expected for v in forms)


def local(path):
    return path.relative_to(ROOT).as_posix()


def package(name):
    require(name.startswith("/Game/BenRenZaiChang/CedarHollow/Art14/"), name)
    return ROOT / "Content" / (name[6:] + ".uasset")


def collect():
    receipt = read(PROOF / "Import.json")
    fbx = read(PROOF / "FBXDelivery.json")
    maps = read(Path(__file__).with_name("Art14Maps.json"))
    require(maps == read(PROOF / "Install.json"), "Map receipts")
    results = {}
    for name, details in maps.items():
        original = read(PROOF / (name + ".json"))
        path = ROOT / "Content/Maps" / (original["file"] + ".umap")
        require(details["verified"] and sha(path) == details["after"], name)
        require(sha(PROOF / "Before" / path.name) == original["hash"] == details["before"], name)
        results[local(path)] = details["after"]
    for name, expected in read(SOURCE / "Textures/Textures.json").items():
        path = SOURCE / "Textures" / name
        require(sha(path) == expected, name)
        with path.open("rb") as f:
            head = f.read(24)
        require(struct.unpack(">II", head[16:]) == (2048, 2048), name)
    surfaces = read(PROOF / "Surfaces.json")
    require(len(surfaces) == 24, "Surface count")
    for name, row in surfaces.items():
        require(sha(package(name)) == row["hash"], name)
    models = {}
    for manifest in sorted(SOURCE.glob("*/Manifest.json")):
        group = manifest.parent.name
        for quality in ("High", "Game"):
            path = manifest.with_name(group + "_" + quality + ".blend")
            require(path.stat().st_size > 1024, path)
        for name, info in read(manifest).items():
            require(name not in models, name)
            path = manifest.with_name(name + ".fbx")
            obj = receipt[name]
            require(sha(path) == info["sha"] == obj["fbx"] == fbx[name], name)
            require(sha(package(obj["path"])) == obj["hash"], name)
            require(info["uv"] and info["tris"] > 0, name)
            if "poses" in info:
                require(sorted(info["poses"]) == obj["poses"], name)
                require(sha(package(obj["path"] + "_Skeleton")) == obj["skeleton"], name)
            else:
                require(info["flat"] == 0 and info["tris"] == obj["tris"] and info["uv"] == obj["uv"], name)
            model = dict(group=group, fbx=local(path), triangles=info["tris"], uv=info["uv"],
                         unreal=obj["path"], original=obj["original"])
            if "poses" in info:
                model["morphs"] = obj["poses"]
            else:
                model.update(bounds_cm=obj["box"], materials=obj["mats"], collision=obj["collision"])
            models[name] = model
    require(len(models) == 140 and models.keys() == fbx.keys() == receipt.keys(), "FBX coverage")
    for folder in (SOURCE, PACKAGE):
        for path in folder.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                results[local(path)] = sha(path)
    sources = [*read(PROOF / "BindingsBefore.json"), "Source/WastelandAdventure/RainNight/WARainNight.cpp",
               "ArtSource/Blender/Prologue/Hands11/Scripts/Contact.py", "Tests/Prologue/CheckHome.py",
               "Tests/Prologue/Art14Maps.json", "Tests/Prologue/VisualWalk.py", local(Path(__file__).resolve())]
    for name in sources:
        results[name] = sha(ROOT / name)
    return dict(models=models, sha256=dict(sorted(results.items())))


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--collect", action="store_true", help="Requires the original Saved evidence. Refuses to overwrite.")
    options = cli.parse_args()
    path = REPORT / "Inventory.json"
    if options.collect:
        data = collect()
        REPORT.mkdir(exist_ok=True, parents=True)
        with path.open("x", encoding="utf8", newline="\n") as out:
            json.dump(data, out, indent=1, sort_keys=True)
            out.write("\n")
    data = read(path)
    transition = ROOT / "Docs/Development/ART15/Transition.json"
    successors = read(transition) if transition.is_file() else {}
    allowed = {k for k in data["sha256"] if k.endswith(".umap")} | {
        "Tests/Prologue/" + name for name in ("AuditArt14.py", "CheckHome.py", "VisualWalk.py")}
    require(set(successors) <= allowed, "Unexpected ART15 scope")
    for rel, expected in data["sha256"].items():
        p = (ROOT / rel).resolve()
        if rel in successors:
            require(successors[rel]["before"] == expected, rel)
            expected = successors[rel]["after"]
        require(p.is_relative_to(ROOT) and matches(p, expected), rel)
    print("Verified", len(data["models"]), "models and", len(data["sha256"]), "files",
          "including", len(successors), "ART15 revisions", sha(path))


if __name__ == "__main__":
    main()

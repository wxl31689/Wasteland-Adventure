"""Validate delivered geometry, texture, map and placement receipts without launching Unreal."""
from pathlib import Path
import json
import hashlib
import math
from collections import Counter

root = Path(__file__).resolve().parents[2]
src = root / "ArtSource/Blender/Art15"
docs = root / "Docs/Development/ART15"


def read(p):
    return json.loads(p.read_bytes())


def check(p, wanted):
    with p.open("rb") as f:
        got = hashlib.file_digest(f, "sha256").hexdigest()
    if got != wanted:
        # Git may convert homogeneous line endings at checkout. Compare only literal
        # LF and CRLF encodings of otherwise identical text, never binary assets.
        if p.suffix.lower() in {".py", ".md", ".json", ".cpp"}:
            raw = p.read_bytes()
            lf = raw.replace(b"\r\n", b"\n")
            forms = (lf, lf.replace(b"\n", b"\r\n"))
            if raw in forms and any(hashlib.sha256(v).hexdigest() == wanted for v in forms):
                return
        raise ValueError(str(p))


def verify():
    if not __debug__:
        raise RuntimeError("Run with Python assertions enabled")
    audit = read(docs / "Release.json")
    ledger = read(src / "Models/Ledger.json")
    geometry = {k: v for k, v in ledger.items() if v.get("sha")}
    assert len(ledger) == 263 and len(geometry) == 192
    assert set(geometry) == set(audit["meshes"]) == set(audit["positions"])
    assert len(audit["surfaces"]) == 23 and len(audit["frames"]) == 9
    for rel, h in audit["files"].items():
        p = (root / rel).resolve()
        assert p.is_relative_to(root)
        check(p, h)
    for name, item in geometry.items():
        fbx = src / "Models/FBX" / (name + ".fbx")
        check(fbx, item["sha"])
        model = audit["meshes"][name]
        assert model["original"] == item["original"] and item["sha"] == model["fbx"]
        assert model["tris"] == item["Game"]["tris"] and model["uv"] == 1
        assert all(math.dist(a, b) < .035 for a, b in zip(model["box"], item["Game"]["box"]))
        position = audit["positions"][name]
        assert position["asset"] == model["hash"] and 0 <= position["mm"] < .12
        if item.get("explicitFrames"):
            proof = audit["frames"][name]
            assert proof["hash"] == model["hash"] and proof["after"]["bad"] == 0
    fittings = read(src / "Close/Fittings.json")
    assert len(fittings) == 9 and fittings.keys() == audit["fittings"].keys()
    for tier in ("Game", "High"):
        result = audit["kitchenClearances"][tier]
        assert result["blend"] == audit["files"]["ArtSource/Blender/Art15/Close/" + tier + ".blend"]
        assert result["doorSweep"]["steps"] == 91 and result["sideClearance"] > 4
        assert result["frontClearance"] > 49 and result["openClearance"] > 10
        assert result["basin"]["samples"] == 252 and result["basin"]["max"] < 68.6
        assert result["support"]["rays"] == 45
        seats = result["support"]["stemSeats"]
        assert len(seats) == 3 and all(89.7 < z <= 90 for z in seats)
    for name, item in fittings.items():
        model = audit["fittings"][name]
        check(src / "Close" / (name + ".fbx"), item["sha"])
        folder = "Kitchen" if item["anchor"]["map"] == "Home" else "Close"
        if name == "SM_CH15_TapSet":
            folder = "Kitchen/Sink"
        assert item["sha"] == model["fbx"] and model["path"].endswith("/" + folder + "/" + name)
        assert model["tris"] == item["Game"]["tris"] > 0 and model["uv"] == 1
        assert model["frames"]["bad"] == 0 and model["frames"]["count"] > 0
        assert model["collision"]["simple"] == model["collision"]["convex"] == 0
        assert len(item["slots"]) == len(model["mats"])
        assert all(math.dist(a, b) < .035 for a, b in zip(model["box"], item["Game"]["box"]))
    for entry in [*audit["meshes"].values(), *audit["surfaces"].values(), *audit["fittings"].values()]:
        assert entry["path"].startswith("/Game/BenRenZaiChang/CedarHollow/Art15/")
        check(root / "Content" / (entry["path"][6:] + ".uasset"), entry["hash"])
    for tile, data in read(src / "Textures/Tiles.json").items():
        assert audit["surfaces"][tile]["source"] == data["sha"]
        check(src / "Textures" / ("T_CH15_" + tile + ".png"), data["sha"])
    old = read(Path(__file__).with_name("Art14Maps.json"))
    scenes = read(Path(__file__).with_name("Art15Maps.json"))
    assert scenes.keys() == old.keys()
    visible = Counter()
    installed = Counter()
    for room, report in scenes.items():
        assert report["verified"] and old[room]["after"] == report["before"]
        changes = report["changes"]
        check(root / audit["maps"][room], report["after"])
        assert len(report["fittings"]) == 3
        for actor, addition in report["fittings"].items():
            name = addition["mesh"].split("/")[-1]
            item = fittings[name]
            anchor = item["anchor"]
            assert anchor["actor"] == actor and anchor["map"] == room
            assert addition["mesh"] == audit["fittings"][name]["path"]
            assert addition["pose"] == anchor["world"] and addition["profile"] == anchor["profile"]
            assert addition["actorLabel"] == anchor["label"] and addition["source"].endswith("/" + item["host"])
            assert addition["cover"] == item["cover"] and addition["follow"] == item["follow"]
            assert not addition["cover"] or not anchor["tags"]
            assert addition["mats"] == [m.split(".")[0] for m in audit["fittings"][name]["mats"]]
            installed[name] += 1
        assert len(changes) == {"Home": 50, "Station": 69, "Campus": 348}[room]
        proxies = {d["proxy"] for d in changes.values() if d["proxy"]}
        assert len(proxies) == (94 if room == "Campus" else 0)
        for row in changes.values():
            if room == "Campus":
                k = row["render"].split("/")[-1]
                assert row["render"] == audit["meshes"][k]["path"]
                assert row["source"] == geometry[k]["original"]
                assert bool(row["proxy"]) == (row["profile"] != "NoCollision")
                visible[k] += 1
            else:
                assert row["render"] == row["source"]
            assert row["mats"] and all(row["mats"])
    assert visible.keys() == geometry.keys()
    assert installed == Counter(fittings.keys())
    assert {k for k, v in fittings.items() if v["cover"]} == {
        "SM_CH15_WaterStation", "SM_CH15_PrivacyScreen", "SM_CH15_Range", "SM_CH15_TapSet", "SM_CH15_ColdStore"}
    assert {k for k, v in fittings.items() if v["follow"]} == {"SM_CH15_ShutterBrass", "SM_CH15_PressedNickel"}
    print("ART15 verified", len(geometry), "meshes,", sum(visible.values()), "campus instances, 119 interior finishes,",
          len(installed), "close details")


if __name__ == "__main__":
    verify()

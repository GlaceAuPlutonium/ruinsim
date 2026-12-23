import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Site:
    latitude: float
    altitude: float

@dataclass(frozen=True)
class Face:
    id: str
    facing: str
    length: float
    width: float
    material: str
    az_deg: float
    alt_deg: float
    sun_map: str | None
    rain_map: str | None

@dataclass(frozen=True)
class Scene:
    site: Site
    res: float
    faces: list[Face]

def parseFacing(code):
    # a = 0,1,2 is X,Y,Z and b = 0,1 is -,+
    assert isinstance(code, str) and len(code)==2 and code[0] in "012" and code[1] in "01", f"Invalid facing code: {code!r}"
    return "XYZ"[int(code[0])] + "-+"[int(code[1])]

def loadScene(path="scene.json"):
    d = json.load(open(path))  # noqa: SIM115
    assert d["version"] == 1, "Unsupported scene version."
    faces = []
    for b in d["buildings"]:
        for o in b["objects"]:
            for f in o["faces"]:
                maps = f.get("maps", {})
                faces.append(Face(
                    id=f"{b['id']}/{o['id']}/{f['id']}",
                    facing=parseFacing(f.get("facing")),
                    length=f["length"], width=f["width"],
                    material=f["material"],
                    az_deg=f["az_deg"], alt_deg=f["alt_deg"],
                    sun_map=maps.get("sun"),
                    rain_map=maps.get("rain"),
                ))
    return Scene(Site(d["site"]["latitude"], d["site"]["altitude"]), d["resolution"], faces)

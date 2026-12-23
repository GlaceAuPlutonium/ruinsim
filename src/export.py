import os

import numpy as np
from PIL import Image

ATLAS_LAYOUT = (("X+", "X-", "Y+"),
                ("Y-", "Z+", "Z-"))

CHANNELS = ("moss", "soil", "mem", "porosity")

def toUint8(a):
    # all four arrays in [0;1], guards against float drift
    return np.round(np.clip(a, 0, 1) * 255).astype(np.uint8)

def exportMaps(face, arrays, out_dir="maps"):
    folder = os.path.join(out_dir, face.id.replace("/", "_"))
    os.makedirs(folder, exist_ok=True)
    for name, a in arrays.items():
        Image.fromarray(toUint8(a)).save(os.path.join(folder, f"{name}.png"))

def exportAtlas(object_id, faces, name, out_dir="maps"):
    missing = {f for row in ATLAS_LAYOUT for f in row} - faces.keys()
    assert not missing, f"{object_id}: missing faces {sorted(missing)}"

    # everyslot takes the largest face size, so faces only ever get upscaled
    tile_h = max(a.shape[0] for a in faces.values())
    tile_w = max(a.shape[1] for a in faces.values())
    atlas = np.zeros((2 * tile_h, 3 * tile_w), dtype=np.uint8)

    for row, names in enumerate(ATLAS_LAYOUT):
        for col, facing in enumerate(names):
            tile = Image.fromarray(toUint8(faces[facing])).resize((tile_w, tile_h), Image.Resampling.NEAREST)
            atlas[row * tile_h:(row + 1) * tile_h, col * tile_w:(col + 1) * tile_w] = tile

    folder = os.path.join(out_dir, object_id.replace("/", "_"))
    os.makedirs(folder, exist_ok=True)
    Image.fromarray(atlas).save(os.path.join(folder, f"{name}.png"))
    return atlas

def exportPacked(object_id, atlases, out_dir="maps"):
    object_name = object_id.replace("/", "_")
    rgba = np.dstack([atlases[name] for name in CHANNELS])
    Image.fromarray(rgba).save(os.path.join(out_dir, object_name, f"{object_name}.png"))

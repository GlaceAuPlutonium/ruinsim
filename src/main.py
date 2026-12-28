import zlib
from concurrent.futures import ProcessPoolExecutor
from itertools import repeat

import matplotlib.pyplot as plt
import numpy as np

from climate import DAYS_PER_YEAR, evap_et0, genClimate
from export import CHANNELS, exportAtlas, exportMaps, exportPacked
from materials import gridDims, loadMaterial
from model import faceRain, posTemp_frac, rainExposure, step
from params import SEED, YEARS
from render import LiveView, plotHistory
from scene import loadOpenMap, loadScene
from seed import (
    rng_dtr,
    rng_hum,
    rng_ph,
    rng_sun,
    rng_temp,
    rng_weather,
    rng_ws,
)
from solar import faceIrradiance


def faceRngs(face):
    ss = np.random.SeedSequence([SEED, zlib.crc32(face.id.encode())])
    seed_tex, seed_bio = ss.spawn(2)
    return np.random.default_rng(seed_tex), np.random.default_rng(seed_bio)

def simulateFace(face, res, n_days, clim, site, live=False):
    rng_tex, rng_bio = faceRngs(face)
    n_rows, n_cols, cell_h, cell_w = gridDims(face.length, face.width, res)
    mat = loadMaterial(face.material, rng_tex, n_rows, n_cols, cell_h, cell_w)

    irr = faceIrradiance(clim["ghi"], face.az_deg, face.alt_deg, site.latitude)
    face_rain = clim["rain"] * rainExposure(face.alt_deg)
    open_map = loadOpenMap(face.rain_map, n_rows, n_cols)

    evap = evap_et0(np.arange(n_days), clim["temp"], clim["tmin"], clim["tmax"], clim["hum"], clim["ghi"], irr, clim["ws"] * 4.87 / np.log(67.8 * 10 - 5.42), mat.albedo_fresh, site.latitude, site.altitude) * posTemp_frac(clim["tmin"], clim["tmax"])

    shape = mat.porosity.shape
    water, water_memory, moss, soil = (np.zeros(shape) for _ in range(4))
    moss_mean = np.zeros(n_days)
    soil_mean = np.zeros(n_days)
    #view = LiveView(water, moss, soil, mat.porosity) if live else None

    for t in range(n_days):
        water, wet_frac, water_memory, moss, soil = step(mat, face_rain[t] * open_map, evap[t], clim["temp"][t], clim["hum"][t], irr[t], water, water_memory, moss, soil, rng_bio)
        moss_mean[t]=moss.mean()
        soil_mean[t]=soil.mean()
        #if view and t % 360 == 0:
        #    view.update(t, wet_frac, moss, soil)
        #if t % 730 == 0:
        #    print("Progress:", round((t*100/n_days), 2), "%")

    hist = {**clim, "evap": evap, "moss": moss_mean, "soil": soil_mean}
    maps = {"moss": moss, "soil": soil, "mem": water_memory, "porosity": mat.porosity}
    print("Finished simulating", face)
    return hist, maps

scene = loadScene()
n_days = DAYS_PER_YEAR * YEARS

rain, pH, temp, tmin, tmax, hum, ghi, ws, wd = genClimate(n_days, rng_weather, rng_ph, rng_temp, rng_dtr, rng_hum, rng_sun, rng_ws, scene.site.latitude)
clim = {"rain": rain, "temp": temp, "tmin": tmin, "tmax": tmax, "hum": hum, "ghi": ghi, "ws": ws, "wd": wd }
print("Climate baked.")

def main():

    results = {}
    objects = {}    # object id -> {facing: maps}
    with ProcessPoolExecutor() as pool:
        if len(scene.faces) == 1:    # live view stays in the main process
            outputs = [simulateFace(scene.faces[0], scene.res, n_days, clim, scene.site, live=True)]
        else:
            outputs = pool.map(simulateFace, scene.faces, repeat(scene.res), repeat(n_days), repeat(clim), repeat(scene.site))

        for face, (hist, maps) in zip(scene.faces, outputs):
            results[face.id] = hist
            np.savez(f"hist_{face.id.replace('/', '_')}.npz", **results[face.id])
            exportMaps(face, maps)

            object_id = face.id.rsplit("/", 1)[0]
            faces = objects.setdefault(object_id, {})
            assert face.facing not in faces, f"{object_id}: two faces are facing {face.facing}"
            faces[face.facing] = maps

    for object_id, faces in objects.items():
        atlases = {}
        for name in CHANNELS:
            atlases[name] = exportAtlas(object_id, {facing: m[name] for facing, m in faces.items()}, name)
        exportPacked(object_id, atlases)

    #for face_id, h in results.items():
    #    plotHistory(h, n_days, title=face_id)
    #plt.show()

if __name__ == "__main__":
    main()
    print("Done.")
    print("0x01")

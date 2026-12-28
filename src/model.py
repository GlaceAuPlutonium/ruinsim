import numpy as np

from params import *
from solar import faceNormal  # pyright: ignore[reportWildcardImportFromLibrary]

_a = np.log(2) / np.log((MOSS_T_MAX - MOSS_T_MIN) / (MOSS_T_OPT - MOSS_T_MIN)) # for cardinalTemp



def step(mat, rain, evap, temp, hum, ghi, w, mem, m, soil, rng_bio):
    # the surface today = bare slab + whatever soil has built up on it
    porosity_eff = mat.porosity + SOIL_EFFECT * soil * (1 - mat.porosity)
    phi = mat.phi_min + (mat.phi_max - mat.phi_min) * porosity_eff
    cap = mat.pore_depth * phi # + DEPR_MM * hollows

    w = w + rain #+ dew #+ leak
    w = w + SPREAD * (neighborSum(w) - 4 * w)
    runoff = np.maximum(w - cap, 0)               # for soil washing
    w = np.minimum(w, cap)                        # after rain, before drying
    evap_cell = max(evap * mat.surf_evap, 1e-6)
    wet_frac = np.minimum(w / evap_cell, 1.0)    # fraction of the day it is wet
    w = np.maximum(w - evap_cell, 0)

    f_T = cardinalTemp(temp)     # 0-1
    f_hum = VAPOR_EFF * max(0.0, min((hum - HUM_ACT_RH) / (HUM_SAT_RH - HUM_ACT_RH), 1.0))
    f_light = max(0.0, min(ghi / GHI_SAT, 1.0))     # maybe use (ghi/GHI_SAT + K), K in [1;1.5] instead
    active = np.maximum(wet_frac, f_hum) * f_T * f_light

    mem = mem + MEMORY * (wet_frac - mem)

    # Moss
    if MOSS_ENABLE and mat.moss:
        can_grow = mem > MOSS_GROW_ABOVE
        dying = mem < MOSS_DIE_BELOW

        nearby_moss = neighborSum(m) / 4
        spore_lands = rng_bio.random(w.shape) < SPORE_CHANCE

        growth = MOSS_GROWTH * (spore_lands + nearby_moss) * (1 - m) * can_grow * active
        dieback = MOSS_DIEBACK * m * dying
        m = np.clip(m + growth - dieback, 0, 1)

        pressure = np.clip(m + nearby_moss, 0, 1)
        wash = mat.wash_coef * runoff ** mat.wash_exp * (1 - pressure) if runoff.any() else 0.
        soil = soil + mat.soil_build * pressure * (1 - soil) - wash
        soil = np.clip(soil, 0, 1)

    return w, wet_frac, mem, m, soil


# ----- side functions -----

def neighborSum(a):
    s = np.zeros_like(a)
    s[:-1, :] += a[1:, :]
    s[1:, :]  += a[:-1, :]
    s[:, :-1] += a[:, 1:]
    s[:, 1:]  += a[:, :-1]

    # Replicate mode="edge" padding by adding the boundary to itself
    s[0, :]  += a[0, :]
    s[-1, :] += a[-1, :]
    s[:, 0]  += a[:, 0]
    s[:, -1] += a[:, -1]
    return s

def posTemp_frac(tmin, tmax): # fraction of the day surface is above 0°C
    k = np.clip((tmin + tmax) / (tmax - tmin), -1, 1)
    return 0.5 + np.arcsin(k) / np.pi

def cardinalTemp(temp):
    x = max(0.0, min(temp - MOSS_T_MIN, MOSS_T_MAX - MOSS_T_MIN))
    f = (2 * x**_a * (MOSS_T_OPT - MOSS_T_MIN)**_a - x**(2*_a)) / (MOSS_T_OPT - MOSS_T_MIN)**(2*_a)
    return max(0.0, min(f, 1.0))

def faceRain(rain, ws, wd, az_deg, alt_deg, k=0.2):
    e, n, up = faceNormal(az_deg, alt_deg)
    toward = np.cos(np.radians(wd) - np.arctan2(e, n))   # wd = where wind comes FROM
    return rain * (max(up, 0) + k * ws * np.hypot(e, n) * np.maximum(toward, 0))

def rainExposure(alt_deg):
    if alt_deg < -1 :
        return 0.0
    return min(1.0, max(np.sin(np.radians(alt_deg)), 0) + WALL_RAIN)

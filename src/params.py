import json
from pathlib import Path

YEARS = 20
SEED = 1685

GROUND_ALBEDO = 0.2

RAIN_PERSISTENCE = 0.3
RAIN_SHAPE = 0.7
WALL_RAIN = 0.28
PH_VAR = 0.15
TEMP_PERSISTENCE = 0.75   # day-to-day correlation of the anomaly (0 = independent)
WET_DTR_EFFECT = 0.35   # wet days have a range ~35% smaller than dry days
DTR_NOISE = 0.25        # day-to-day variation of the range (fraction)
MIN_DTR = 1.0
RAIN_HUM_EFFECT = 0.5     # fraction of the headroom gained on a wet day
HUM_NOISE = 0.25          # std of the anomaly, as a fraction of the headroom
HUM_PERSISTENCE = 0.6
MIN_HUM = 0.15            # safety floor
HUM_TEMP_COUPLING = 0.2
WET_KT_EFFECT = 0.25
KT_NOISE = 0.11
SUN_PERSISTENCE = 0.30
WET_WS_EFFECT = 0.35
WS_NOISE = 0.45
WS_PERSISTENCE = 0.6
SPREAD = 0.2
MEMORY = 0.02
MOSS_GROW_ABOVE = 0.22
MOSS_DIE_BELOW = 0.10
SPORE_CHANCE = 0.00002
MOSS_GROWTH = 0.028
MOSS_DIEBACK = 0.01
MOSS_T_MIN = 0
MOSS_T_OPT = 18
MOSS_T_MAX = 32
HUM_ACT_RH = 0.86     # ≈30% NP documented at 86% RH; lowest activations 76-80% (but lichens)
HUM_SAT_RH = 0.95     # field bryophyte sites with RH >95% are continuously active
VAPOR_EFF  = 0.28      # vapor-only NP ≈ 30-50% of liquid-water NP (Phinney/Worthy)
GHI_SAT = 3.0       # MJ/m2/day ≈ 20% of ~15 MJ summer clear-sky — moss saturates well below full sun
MOSS_ENABLE = True
SOIL_EFFECT = 0.6        # max fraction of the porosity gap that soil

_HERE = Path(__file__).resolve().parent
_live = Path("params.json")
_path = _live if _live.is_file() else (_HERE / "params.json")
with open(_path) as _f:
    _P = json.load(_f)
for _k, _v in _P.items():
    globals()[_k] = _v

assert 0<=TEMP_PERSISTENCE < 1, "TEMP_PERSISTENCE must be between 0 and 1 else the temperature calculation will fail"
assert 0 <= WET_DTR_EFFECT < 1
assert DTR_NOISE >= 0
assert KT_NOISE >= 0, "KT_NOISE can't be negative."
assert 0 <= SUN_PERSISTENCE < 1, "SUN_PERSISTENCE must be a percentage."
assert SPREAD <= 0.25, "SPREAD must be <= 0.25 or the water spreading becomes unstable"
assert MOSS_T_MIN < MOSS_T_OPT < MOSS_T_MAX, "cardinal temps must be strictly ordered"

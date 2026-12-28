# Time damage simulation engine

Simulating the damages of time on actual human structures, with real world data and realistic decay 🌿 🏢

### **WIP**

## What is this ?

A project I've had in mind for a long time : simulating time on human infrastructures. \
I've always loved the The Last Of Us or Horizon Zero Dawn world aesthetic, buildings decaying, nature taking control once again, so basically post-apo (or post-post-post apo for HZD). And that got me wondering : What if this building stood untounched for dozens or hundreds of years ? What would it look like ? \
\
That's the idea : Taking a normal building, passing it through an engine that simulates rain, weather, erosion, nature growing, materials deteriorating, structures failing and falling, etc.. and outputting a 3d environment you can explore and walk through.

## How the program works

This program only simulates decay, its output data is meant to be hooked into a game engine like Unreal Engine to be reconstructed in 3D. \
An UE5 build to reconstruct the 3D scene is being developped, source code not shared for now.

The simulation runs on any 6-sided object, with their properties described in `scene.json`, one step per day, for `YEARS` amount of years.

1. `scene.py`, `materials.py` and `params.py` load their respective JSONs into the program. `scene.py` also loads the rainmap for each face.
2. `climate.py` pre-computes the full climate history before the simulation : wet/dry Markovdays with spell clustering, gamma-distributed rain amounts, temperature, humidity, radiation, wind, all based off Lyon-Bron 1991–2020 normals, plus FAO-56 Penman-Monteith evaporation.
3. `model.py` builds each face of each object (1 per CPU thread), runs the daily chain and store the face values as npz files. Also calls `solar.py` functions.
4. `export.py` outputs an RGBA PNG texture map of each object, respectively moss, mem, soil and porosity channels.
5. `main.py` ties everything together : climate, model over N years, export, multithreading, etc..
6. `render.py` (debugging/development purposes only, currently unused) draws the live 2×2 live view window and the final history plot.

`scene.json` holds the scene .. and object properties. \
`materials.json` holds materials properties. \
`params.json` holds parameters. \
`solar.py` holds functions to determine local irradiance at a time of year, based of GHI, sun position and face orientation.

## Roadmap

**Planned :**

- QoL dev/testing UI with progressbar and UE5/Py parameters 
- UE5 raycasts sun-shadow coverage maps
- UE5 better concrete and moss materials
- Accurate material pH and albedo evolution in time (prob diff eq.)
- Material-dependent evap_et0()
- Water pH changing on material contact
- More realistic concrete wetting/drying ?
- Material-aware moss growth model (materials.json being mostly ignored)
- Correct wind direction model 
- Wind-driven rain and (maybe ?) remove rainExposure()
- Add shingle material
- Add *visual* material weathering
- Resolution scaling of SPREAD, MOSS_GROWTH and SPORE_CHANCE (if I ever feel like it)
- Vapor in water memory (currently only tracks wet_frac)
- Sublimation of frozen water
- Weather-dependent moss death
- Spore germination (not spawning) depending on RH, mem and other stuff
- Slow constant dust/pollen/dirt/something deposition (whatever that means it was written on the todo list one day at 2am)
- Dew (tried it, failed, vapor gate for now)
- UE5 generates AO maps and curvature maps of objects
- **Add physical erosion and weathering**
- **Add vines and other plants/species ? Depending on environments/materials ?**
- **Add materials wearout, stress and rupture** (without FEM else computer kaboom)
- Optional additions later like snow, cracking by roots, etc...
- Final goal is a chain of events such as roof leak → wood rot → partial collapse → skylight reaches new places → moss and young trees below → pretty :D

**In a different timeline probably because it's so far away : real-world data and scaling**
- First with a few real buildings and their surrounding terrain, classify materials and building parts
- Replace monthly table with real location-specific climate data (as a JSON file ?)
- Actual real world building with procedural interiors but that seems a bit far-fetched

## Running it

### With uv (recommended)

If you use `uv`:
```plain
uv sync
uv run src/main.py
```

### Manually

You can run it manually, you need the following dependencies :
- `numpy`
- `matplotlib`
- `Pillow`

Using Python 3.15

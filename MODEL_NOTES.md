# Model notes

A Blender 5.3 Cycles model of Jeddah Tower and its district. Python scripts in `scripts/` generate it. Units are metres.

Sources and licences are in [CREDITS.md](CREDITS.md).

## Files

| Path | Contents |
| --- | --- |
| `jeddah_tower.blend` | The saved scene, with one camera per view |
| `library/` | Models, textures and HDRI skies used by the scene |
| `scripts/` | The Python that builds and renders the scene |
| `renders/` | Rendered stills |

Keep `library/` beside `jeddah_tower.blend`. The file uses relative paths to it. If you move one without the other, textures and skies will be missing.

## Collections

| Collection | Contents |
| --- | --- |
| `01_TOWER` | Facade, structure, sky terrace, entrance canopy |
| `02_SITE` | Terrain, roads, plaza and podium, water, mall pavilions, shops |
| `03_BUSINESS_DISTRICT` | Surrounding towers and city trees |
| `04_INTERIORS` | Grand lobby and one sky residence |
| `05_LANDSCAPE_LIFE` | Palms, trees, shrubs, people, vehicles, boats, street furniture |
| `06_CLOUD_SEA` | Cloud volume. Hidden in the viewport and in renders by default |

## Open and render a view

1. Open `jeddah_tower.blend` in Blender 5.3.
2. In the Outliner, find a camera named `CAM_<view>`, for example `CAM_hero_water`.
3. Select it and press Ctrl+Numpad 0 to make it the active camera.
4. Set the resolution in Output Properties. Each view was framed for its own aspect ratio, listed in `scripts/shots.py`.
5. Press F12.

A camera stores position, lens and shift only. Sky, exposure and light levels are scene settings. The file opens with the `hero_water` settings.

For `CAM_clouds`, also enable `06_CLOUD_SEA` for rendering and set Cycles volume bounces to 4.

To render a view with all its settings applied, use `shots.py`. The arguments are output folder, resolution scale, samples, then one or more view names without the `CAM_` prefix:

```sh
cd scripts
/Applications/Blender.app/Contents/MacOS/Blender -b ../jeddah_tower.blend --python shots.py -- ../renders 0.5 128 hero_water
```

This overwrites any image of the same name in the output folder.

## Day and dusk values

Light levels are Value nodes inside the materials, found by node name. The same name can occur in several materials. Change all of them together. `set_value(name, value)` in `scripts/common.py` does this.

| Node | Controls | Day | Dusk |
| --- | --- | --- | --- |
| `STRENGTH` | Interior lights | 1.5 | 7.0 |
| `CITYLIGHT` | Lit windows in the district | 0 | 0.14 |
| `LAMP` | Street and road lamps | 0 | 14.0 |
| `HEADLIGHT` | Car headlights | 1.0 | 12.0 |
| `TAILLIGHT` | Car tail lights | 0.4 | 3.0 |
| `BLADE` | Glow on the blade material | 0 | 0.22 |
| `ROADGLOW` | Warm glow on the road surface | 0 | 0.015 |

The dusk views also use a different sky, a lower sky strength and a higher exposure. The values are in `scripts/shots.py`.

## Rebuild

```sh
cd scripts && /Applications/Blender.app/Contents/MacOS/Blender -b --python build.py -- out.blend
```

This writes `out.blend` with the full scene but without the per-view cameras. `library/` must be in place first.

`final.py` adds the `CAM_*` cameras, saves the scene with relative paths, and then renders every view. Run it from `scripts/`. The arguments are the output file, renders folder, resolution scale and samples:

```sh
/Applications/Blender.app/Contents/MacOS/Blender -b out.blend --python final.py -- "$PWD/../jeddah_tower.blend" "$PWD/../renders" 1 256
```

This overwrites `jeddah_tower.blend` and the existing renders. The scale and sample count shown are examples.

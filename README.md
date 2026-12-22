# Jeddah Tower in Blender

A detailed Blender 5.3 (Cycles) model of Jeddah Tower and its waterfront district, generated entirely by Python scripts.

![The tower from the water](renders/hero_water.png)

An independent visualisation. It is not affiliated with or endorsed by the architect or the developer, and it is not for construction.

| | |
| --- | --- |
| ![Dusk over the district](renders/dusk_aerial.png) | ![Façade with cloud reflections](renders/facade.png) |
| ![Shopping street](renders/business.png) | ![Coffee shop](renders/coffee.png) |
| ![Grand lobby](renders/lobby.png) | ![Sky residence](renders/residence2.png) |

## What is modelled

- **Tower:** three tapering wings, the spire, individually modelled façade panels, curved balconies, the sky terrace at 630 m and the entrance canopies.
- **Interiors:** the grand lobby, a double-height sky residence and furnished shops.
- **District:** 12 office and hotel towers, a mall, and 95 shop units built from 8 furnished designs with Arabic and English signs.
- **Surroundings:** lagoon, promenade, bridges, gardens, traffic, people and the wider city, with day, golden-hour and dusk skies.

## Open it

Download `jeddah_tower_packed.blend` from [Releases](../../releases). Textures are included. It needs Blender 5.3 and works best with 16 GB of memory or more.

## Build it yourself

```sh
cd scripts
python3 fetch_assets.py                                    # downloads about 1 GB of free assets
blender -b --python build.py -- ../jeddah_tower.blend      # builds the scene
blender -b ../jeddah_tower.blend --python shots.py -- ../renders 0.6 32 hero_water
```

See [MODEL_NOTES.md](MODEL_NOTES.md) for the collections, cameras and lighting controls.

## Credits

Assets are from Poly Haven (CC0), plus the Khronos "CarConcept" car (CC-BY 4.0). Design references and full attribution are in [CREDITS.md](CREDITS.md).

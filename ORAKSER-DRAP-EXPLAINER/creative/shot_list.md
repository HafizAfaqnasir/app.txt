# Shot List

Generated from `blender/scripts/shot_table.py` (the single source of truth for timing). 30 fps, frames are 1-based.
Cx = complexity (1 simple, 2 medium, 3 heavy: glass, particles, many objects). Shot content: see `storyboard.md`.

| Shot | Scene | In (s) | Out (s) | Frames | Range | Blender scene | Cx | Est. 1080p render |
|---|---|---|---|---|---|---|---|---|
| S01-A | 01 | 0.0 | 3.5 | 105 | 1–105 | `sc01_opening` | 2 | 0.6 h |
| S01-B | 01 | 3.5 | 6.5 | 90 | 106–195 | `sc01_opening` | 3 | 1.0 h |
| S01-C | 01 | 6.5 | 10.0 | 105 | 196–300 | `sc01_opening` | 2 | 0.6 h |
| S02-A | 02 | 10.0 | 14.0 | 120 | 301–420 | `sc02_drap` | 2 | 0.7 h |
| S02-B | 02 | 14.0 | 18.5 | 135 | 421–555 | `sc02_drap` | 2 | 0.8 h |
| S02-C | 02 | 18.5 | 22.0 | 105 | 556–660 | `sc02_drap` | 1 | 0.3 h |
| S03-A | 03 | 22.0 | 25.5 | 105 | 661–765 | `sc03_products` | 3 | 1.2 h |
| S03-B | 03 | 25.5 | 28.5 | 90 | 766–855 | `sc03_products` | 3 | 1.0 h |
| S03-C | 03 | 28.5 | 31.0 | 75 | 856–930 | `sc03_products` | 3 | 0.8 h |
| S03-D | 03 | 31.0 | 34.5 | 105 | 931–1035 | `sc03_products` | 3 | 1.2 h |
| S03-E | 03 | 34.5 | 38.0 | 105 | 1036–1140 | `sc03_products` | 2 | 0.6 h |
| S04-A | 04 | 38.0 | 42.0 | 120 | 1141–1260 | `sc04_lanes` | 2 | 0.7 h |
| S04-B..I | 04 | 42.0 | 60.0 | 540 | 1261–1800 | `sc04_lanes` | 3 | 6.0 h |
| S04-J | 04 | 60.0 | 62.0 | 60 | 1801–1860 | `sc04_lanes` | 2 | 0.4 h |
| S05-A | 05 | 62.0 | 66.0 | 120 | 1861–1980 | `sc05_devices` | 3 | 1.3 h |
| S05-B | 05 | 66.0 | 70.5 | 135 | 1981–2115 | `sc05_devices` | 2 | 0.8 h |
| S05-C | 05 | 70.5 | 78.0 | 225 | 2116–2340 | `sc05_devices` | 2 | 1.4 h |
| S06-A | 06 | 78.0 | 82.0 | 120 | 2341–2460 | `sc06_desk` | 3 | 1.3 h |
| S06-B | 06 | 82.0 | 86.0 | 120 | 2461–2580 | `sc06_desk` | 2 | 0.7 h |
| S06-C | 06 | 86.0 | 90.5 | 135 | 2581–2715 | `sc06_desk` | 2 | 0.8 h |
| S06-D | 06 | 90.5 | 96.0 | 165 | 2716–2880 | `sc06_desk` | 3 | 1.8 h |
| S06B-A | 06 | 96.0 | 101.0 | 150 | 2881–3030 | `sc06b_ip` | 2 | 0.9 h |
| S07-A | 07 | 101.0 | 108.0 | 210 | 3031–3240 | `sc07_reveal` | 3 | 2.3 h |
| S07-B | 07 | 108.0 | 113.0 | 150 | 3241–3390 | `sc07_reveal` | 2 | 0.9 h |
| S07-C | 07 | 113.0 | 120.0 | 210 | 3391–3600 | `sc07_reveal` | 1 | 0.7 h |

**Total:** 3600 frames (120.0 s). Estimated EEVEE 1080p render on this machine: **29 h** (excluding previews and re-renders).

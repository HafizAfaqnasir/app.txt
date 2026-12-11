# Production Report: Phase 1 (Pre-production)

Date: 11 Dec 2026 · Stage: **awaiting creative approval** · Nothing has been rendered for the film yet (only engine benchmarks).

## D. Scene-by-scene production breakdown

| Scene | Blender file | Build approach | Key technical risks |
|---|---|---|---|
| 01 Opening | `sc01_opening.blend` | Procedural capsule (two lathe profiles, seam bevel); particle system → curve via Python (particles are baked to positions, then lerped onto the line curve); line = bevelled curve with emission | Glass/translucent capsule in EEVEE needs screen-space refraction tuning; particle-to-line morph done in script, not sim |
| 02 DRAP | `sc02_drap.blend` | Monolith from 3 bevelled slabs; gallery = simple planes with trim; satellite plinths reuse S03 assets (linked library) | Volumetric haze is costly on CPU; keep density low, limit to S02-A |
| 03 Products | `sc03_products.blend` | 5 hero sets modelled by script (bottle, blister, vials, devices, herbal carton); labels = our own 2D designs rendered as textures | Heaviest scene: glass + transmission + many objects. Highest render time |
| 04 Lanes | `sc04_lanes.blend` | Array of 8 lanes, frosted-glass tiles (rough transmission), emblem objects; titles **composited later**, not modelled | Frosted glass is noisy in software GL; fallback is a pre-blurred "glass" card composite |
| 05 Devices | `sc05_devices.blend` | 4 pedestals + licence slab + 2 track curves; class plates as extruded text (Latin only) | Top-down legibility of track diagram at 9:16 crop |
| 06 Desk | `sc06_desk.blend` | Desk set with walnut/Corian PBR (procedural textures), folder, pen, papers (cloth-free, rigid animation) | Wood realism without image textures; may use CC0 Poly Haven textures (licence-clean) |
| 06B IP | `sc06b_ip.blend` | Reuses capsule and bottle; line traces label; capsule → white patent-style line drawing (Freestyle lines or curve outlines) | Freestyle line rendering in EEVEE on CPU; fallback: modelled curve outlines |
| 07 Reveal | `sc07_reveal.blend` | Linked hero assets on an arc; line morphs into ellipse → red O; logo PNG/SVG as alpha plane for the hand-off, final lockup composited | Logo resolution: needs vector from client for a crisp finish |

**Typography (English + Urdu) is not rendered in Blender.** Blender 4.0 cannot shape Nastaliq script (no complex-text shaping), so Urdu would render broken. All titles and captions are built as HTML/CSS (Chrome does correct Urdu shaping), rendered to transparent PNG sequences with Playwright, and composited in FFmpeg. This also keeps text razor-sharp and editable.

**Edit/compositing:** FFmpeg filter graphs (scripted, repeatable) for assembly, grade (a navy/cyan LUT), text overlays, audio mix and the 16:9 / 9:16 / 1:1 versions. 9:16 and 1:1 get **re-framed camera renders** for the key shots (not just a centre crop), so text never falls off-frame.

## E. Required 3D assets (all original or CC0)

| Asset | Used in | Source |
|---|---|---|
| Capsule (2-part) | 01, 07 | Model (script) |
| Particle-to-line rig + the line (curve + emission material) | all | Script |
| Gallery architecture (walls, floor, ceiling slot) | 01, 02, 03 | Model (script) |
| Framework monolith (3 slabs) | 02 | Model |
| Amber bottle 60 ml + cap, blister pack, tablets | 03, 04, 07 | Model |
| Vials + crimp + tray, frost slab | 03, 07 | Model |
| Pulse oximeter, thermometer, patient monitor, infusion pump, abstract implant | 03, 05, 07 | Model (generic designs, no real brands) |
| Dropper bottle, kraft carton, dried leaves, soft-gels | 03, 04 | Model; leaves possibly CC0 scan (Poly Haven) |
| Lane hall: rails, 8 frosted tiles, 8 emblem objects (dossier, folder, facility miniature, container, calendar, document stack, pen) | 04 | Model |
| Device showroom: pedestals, class plates, licence slab, factory and container miniatures | 05 | Model (reuse S04 miniatures) |
| Desk set: desk, laptop (closed), leather folder, notepad, papers, calendar, pen | 06 | Model + CC0 textures |
| Generic labels and packaging artwork (our own designs) | 03–07 | 2D (made here) |
| Orakser logo (vector preferred) | 01, 07 | **Client** |
| Fonts: Inter Tight / Manrope, Noto Nastaliq Urdu, Noto Naskh Arabic | all | Google Fonts (SIL OFL) |

No paid or unlicensed libraries. If Poly Haven/Sketchfab assets are used, only CC0 / CC-BY, logged in `assets/ASSET_INVENTORY.md`.

## F. Software and dependency report (verified in this environment)

| Item | Status | Notes |
|---|---|---|
| Blender | **4.0.2** (Ubuntu build), headless | ✅ Works from Python scripts (`blender -b -P`) |
| Cycles (CPU) | ✅ works | 1080p, 128 spp, trivial scene: **44 s/frame**. **No OpenImageDenoise in this build** (denoising fails) |
| EEVEE | ✅ works after installing Mesa EGL (done) | Software OpenGL (llvmpipe): **6.5 s/frame** on the same test scene. Chosen engine |
| GPU | ❌ none | 4 CPU cores, 15 GB RAM, ~12 GB free disk |
| Blender MCP (live Blender) | ❌ not connected | The MCP addon expects a running Blender UI on localhost:9876. Not needed: everything runs from Python scripts |
| FFmpeg | ✅ N-129786 (2026) | Assembly, grade, overlays, audio, exports |
| Chromium + Playwright | ✅ pre-installed | Urdu/English typography rendering |
| Python | ✅ 3 + numpy + Pillow | scipy not installed (pip available) |
| orakser.com, dra.gov.pk, edrap.dra.gov.pk | ❌ blocked by network policy | Research done from search-index snippets only |
| **Urdu voice (TTS)** | ⚠️ see below | |
| Music generation | ⚠️ ACE-Step not set up here (CPU-only would be very slow) | Plan: compose an original score procedurally (Python synthesis), or licence a library track |
| SFX | ✅ synthesisable here (numpy) | Material taps, tones, airs; no stock whooshes |

**Urdu voice-over options (award-grade needs a human):**
1. **Recommended: professional Urdu voice artist.** Record from `creative/script.md` (the Roman Urdu line is the artist's guide). Deliver 48 kHz / 24-bit WAV, dry. This is the only route that gives a truly premium, trustworthy Urdu read.
2. **ElevenLabs (multilingual)**: needs your API key added via the environment's credential form. Quality is good but Urdu prosody should be checked by a native ear. Paid.
3. **Meta MMS-TTS Urdu** (`facebook/mms-tts-urd-script_arabic`, reachable via Hugging Face): usable **only as a scratch/guide track for timing**. Its licence is **CC-BY-NC 4.0 (non-commercial)**, so it must not be in the delivered commercial film, and its sound is noticeably synthetic.
4. Microsoft Edge neural voices (ur-PK-AsadNeural): **blocked** by the network here.

Proposed plan: build the animatic with an MMS scratch VO (timing only), lock the edit, then replace it with the final human/ElevenLabs VO.

## G. Estimated rendering workload

| Pass | Resolution | Frames | Est. time (this machine) |
|---|---|---|---|
| Style frames (7 stills, one per scene) | 1080p | 7 | ~1 h incl. iterations |
| Animatic / preview pass | 960×540, low samples | 3,450 | ~5–7 h |
| **Final, EEVEE** | **1920×1080** | 3,600 | **≈ 29 h** (estimate from `shot_table.py`; heavy glass scenes dominate) |
| Re-framed 9:16 / 1:1 key shots | 1080×1920 / 1080×1080 | ~1,500 | ~10–12 h |
| Final 4K, EEVEE | 3840×2160 | 3,450 | ≈ 110 h: **not practical here** |
| Final 4K, Cycles CPU | 3840×2160 | 3,450 | several hundred hours: **not feasible** |

**Honest 4K position:** a true native 4K photoreal master needs a GPU (a rented cloud GPU or a render farm running the same `.blend` files and scripts; roughly 3–8 h on one modern NVIDIA GPU with Cycles + OptiX denoise). Without one, the deliverable here is a **native 1080p master**, plus a **4K upscale** clearly labelled as upscaled, not native. The `.blend` files are built so they can be sent to a GPU farm unchanged.

Container note: this cloud session is temporary. Long renders run in chunks per shot; progress is saved to the repo branch (code, `.blend`, docs). Large video files go to a delivery location you choose (GitHub rejects files over 100 MB).

## H. Information requiring client confirmation

**Blocking (needed before script lock):**
1. ✅ **Confirmed:** all 8 DRAP service categories, plus intellectual property (new Scene 06B, 5 s; film now 2:00).
2. Regulatory review of `research/drap_service_audit.md` §2–§4, especially *Class A → Enlistment, B/C/D → Registration*, and how biologicals should be described.
3. Pronunciation and spelling of ORAKSER in Urdu (draft: اوراکسر).
4. ✅ **Confirmed:** 0300 0091881 (Call/WhatsApp, free consultation) · info@orakser.com · 33/C2, Sunset Commercial Street-1, DHA Phase-2, Karachi · Instagram/Facebook/LinkedIn/X icons.
4b. IP services named on screen: Trademark · Design · Patent. OK?

**Needed before final render:**
5. Vector logo (SVG/AI/EPS) and a reversed version for dark backgrounds.
6. Voice route: human artist (recommended) / ElevenLabs / other.
7. Accent colour: Orakser red (proposed) instead of the brief's gold?
8. On-screen language: English titles + Urdu subtitles (proposed), or Urdu-only titles?
9. Approval of the end-card legal line (independent consultancy, not affiliated with DRAP).
10. 4K route: GPU render (cost) or 1080p native + labelled 4K upscale.

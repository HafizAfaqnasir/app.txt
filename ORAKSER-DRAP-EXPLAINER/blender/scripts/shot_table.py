"""Single source of truth for shot timing. Used by the docs and, later, by the Blender/edit scripts."""
FPS = 30
SHOTS = [  # (id, scene, start_s, end_s, blender_scene, complexity 1-3)
 ("S01-A",1,0.0,3.5,"sc01_opening",2),("S01-B",1,3.5,6.5,"sc01_opening",3),("S01-C",1,6.5,10.0,"sc01_opening",2),
 ("S02-A",2,10.0,14.0,"sc02_drap",2),("S02-B",2,14.0,18.5,"sc02_drap",2),("S02-C",2,18.5,22.0,"sc02_drap",1),
 ("S03-A",3,22.0,25.5,"sc03_products",3),("S03-B",3,25.5,28.5,"sc03_products",3),("S03-C",3,28.5,31.0,"sc03_products",3),
 ("S03-D",3,31.0,34.5,"sc03_products",3),("S03-E",3,34.5,38.0,"sc03_products",2),
 ("S04-A",4,38.0,42.0,"sc04_lanes",2),("S04-B..I",4,42.0,60.0,"sc04_lanes",3),("S04-J",4,60.0,62.0,"sc04_lanes",2),
 ("S05-A",5,62.0,66.0,"sc05_devices",3),("S05-B",5,66.0,70.5,"sc05_devices",2),("S05-C",5,70.5,78.0,"sc05_devices",2),
 ("S06-A",6,78.0,82.0,"sc06_desk",3),("S06-B",6,82.0,86.0,"sc06_desk",2),("S06-C",6,86.0,90.5,"sc06_desk",2),("S06-D",6,90.5,96.0,"sc06_desk",3),
 ("S06B-A",6,96.0,101.0,"sc06b_ip",2),
 ("S07-A",7,101.0,108.0,"sc07_reveal",3),("S07-B",7,108.0,113.0,"sc07_reveal",2),("S07-C",7,113.0,120.0,"sc07_reveal",1),
]
SEC_PER_FRAME_1080 = {1: 12, 2: 22, 3: 40}  # EEVEE on Mesa software GL, 4-core CPU (estimate from 6.5 s baseline)

if __name__ == "__main__":
    tot_f = tot_s = 0
    print("| Shot | Scene | In (s) | Out (s) | Frames | Range | Blender scene | Cx | Est. 1080p render |")
    print("|---|---|---|---|---|---|---|---|---|")
    for sid, sc, a, b, bs, cx in SHOTS:
        f0, f1 = round(a*FPS)+1, round(b*FPS); n = f1-f0+1
        s = n*SEC_PER_FRAME_1080[cx]; tot_f += n; tot_s += s
        print(f"| {sid} | {sc:02d} | {a:.1f} | {b:.1f} | {n} | {f0}–{f1} | `{bs}` | {cx} | {s/3600:.1f} h |")
    print(f"\n**Total:** {tot_f} frames ({tot_f/FPS:.1f} s). Estimated EEVEE 1080p render on this machine: **{tot_s/3600:.0f} h** (excluding previews and re-renders).")

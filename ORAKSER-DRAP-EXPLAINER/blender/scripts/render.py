"""blender -b <file.blend> -P render.py -- <out_dir> <start> <end> [percent] [samples] [step]
Renders frames start..end (inclusive) as PNG; skips frames that already exist (resumable)."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]
out, f0, f1 = a[0], int(a[1]), int(a[2])
pct = int(a[3]) if len(a) > 3 else 100
spp = int(a[4]) if len(a) > 4 else None
step = int(a[5]) if len(a) > 5 else 1
s = bpy.context.scene
s.render.resolution_percentage = pct
if spp: s.eevee.taa_render_samples = spp
os.makedirs(out, exist_ok=True)
t0 = time.time(); n = 0
for f in range(f0, f1 + 1, step):
    p = os.path.join(out, f"f_{f:04d}.png")
    if os.path.exists(p): continue
    s.frame_set(f); s.render.filepath = p
    bpy.ops.render.render(write_still=True); n += 1
    print(f"FRAME {f} done {time.time()-t0:.0f}s total", flush=True)
print(f"RENDERED {n} frames in {time.time()-t0:.0f}s")

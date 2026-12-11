"""Assemble the 16:9 film: scene image sequences + end card + overlays + mix.

  python3 assemble.py review   # preview renders (odd frames, 960x540) -> REVIEW cut
  python3 assemble.py final    # full 1080p renders -> master

Audio: VO dominant, music ducked under VO (sidechain), SFX; two-pass loudnorm -14 LUFS / -1 dBTP.
"""
import json, pathlib, subprocess, sys

MODE = sys.argv[1] if len(sys.argv) > 1 else "review"
ROOT = pathlib.Path(__file__).resolve().parents[2]
R = ROOT / "renders"
SCENES = ["sc01_opening", "sc02_drap", "sc03_products", "sc04_lanes", "sc05_devices",
          "sc06_desk", "sc06b_ip", "sc07_reveal"]
SRC = R / ("previews/scenes" if MODE == "review" else "scenes")
FR = 15 if MODE == "review" else 30          # review renders every 2nd frame
OUT = ROOT / "exports" / ("review" if MODE == "review" else "master")
OUT.mkdir(parents=True, exist_ok=True)
VO = ROOT / "audio/voiceover/voiceover_SCRATCH_mms_noncommercial.wav"
MUSIC = ROOT / "audio/music/score_bed.wav"
SFX = ROOT / "audio/sfx/sfx_track.wav"
ENDCARD = R / "previews/endcard/endcard_16x9.png"
CUES = json.loads((ROOT / "editing/project/overlays/cues.json").read_text())
OVL = R / "overlays"
SCENE_END = 113.0


def run(cmd):
    print(" ".join(str(c) for c in cmd)[:300], "...")
    subprocess.run([str(c) for c in cmd], check=True)


def mix():
    out = ROOT / "audio/mix" / f"mix_{MODE}.wav"
    out.parent.mkdir(parents=True, exist_ok=True)
    graph = ("[0:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=1.0,asplit=2[vo][key];"
             "[1:a]volume=-15dB[mu];"
             "[mu][key]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=450:makeup=1[mud];"
             "[2:a]volume=-2dB[sx];"
             "[vo][mud][sx]amix=inputs=3:normalize=0:duration=longest,atrim=0:120[m]")
    tmp = out.with_suffix(".pre.wav")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", VO, "-i", MUSIC, "-i", SFX,
         "-filter_complex", graph, "-map", "[m]", "-ar", "48000", tmp])
    p = subprocess.run(["ffmpeg", "-hide_banner", "-i", tmp, "-af",
                        "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json", "-f", "null", "-"],
                       capture_output=True, text=True)
    j = p.stderr[p.stderr.rfind("{"):]
    m = json.loads(j[:j.find("}") + 1])
    ln = ("loudnorm=I=-14:TP=-1.5:LRA=11:linear=true:"
          f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}")
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", tmp, "-af", ln, "-ar", "48000", out])
    tmp.unlink()
    return out


def video(audio):
    inputs, fc = [], []
    for k, s in enumerate(SCENES):
        inputs += ["-framerate", FR, "-pattern_type", "glob", "-i", str(SRC / s / "f_*.png")]
        fc.append(f"[{k}:v]fps=30,scale=1920:1080:flags=lanczos,setsar=1,format=yuv420p[s{k}]")
    n = len(SCENES)
    fc.append("".join(f"[s{k}]" for k in range(n)) + f"concat=n={n}:v=1:a=0,trim=0:{SCENE_END},setpts=PTS-STARTPTS[base]")
    # end card: slow push-in, crossfade from the reveal
    inputs += ["-loop", "1", "-framerate", 30, "-t", 7.4, "-i", ENDCARD]
    fc.append(f"[{n}:v]scale=3840:2160,zoompan=z='1+0.035*on/222':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1920x1080:fps=30,"
              "format=yuv420p,setsar=1[ec]")
    fc.append(f"[base][ec]xfade=transition=fade:duration=0.5:offset={SCENE_END - 0.4}[v0]")
    last, idx = "v0", n + 1
    for c in CUES:
        if MODE != "review" and c["style"] == "tag":
            continue
        dur = c["t1"] - c["t0"]
        inputs += ["-loop", "1", "-framerate", 30, "-t", round(dur, 3), "-i", str(OVL / f"{c['id']}.png")]
        fd = 0.0 if c["style"] == "tag" else min(0.5, dur / 4)
        f = f"[{idx}:v]format=rgba"
        if fd:
            f += f",fade=in:st=0:d={fd}:alpha=1,fade=out:st={dur - fd:.3f}:d={fd}:alpha=1"
        fc.append(f + f",setpts=PTS-STARTPTS+{c['t0']}/TB[o{idx}]")
        fc.append(f"[{last}][o{idx}]overlay=eof_action=pass:enable='between(t,{c['t0']},{c['t1']})'[w{idx}]")
        last, idx = f"w{idx}", idx + 1
    fc.append(f"[{last}]fade=out:st=119.6:d=0.4:color=0x050D18,trim=0:120,format=yuv420p[vout]")
    inputs += ["-i", audio]
    name = "ORAKSER_DRAP_Explainer_16x9_REVIEW_scratchVO.mp4" if MODE == "review" else "ORAKSER_DRAP_Explainer_16x9_1080p_master.mp4"
    out = OUT / name
    script = OUT / "filter.txt"
    script.write_text(";\n".join(fc))
    run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-stats", *inputs,
         "-filter_complex_script", script, "-map", "[vout]", "-map", f"{idx}:a",
         "-c:v", "libx264", "-preset", "medium", "-crf", "18" if MODE != "review" else "20",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart",
         "-c:a", "aac", "-b:a", "256k", "-t", "120", out])
    return out


if __name__ == "__main__":
    a = mix()
    print("mix:", a)
    print("video:", video(a))

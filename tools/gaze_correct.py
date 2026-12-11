"""Eye-contact (gaze) correction for a video file, CPU.

    /opt/ves/cache/gaze-venv/bin/python tools/gaze_correct.py <in.mp4> <out.mp4> [--backend dlib]

Redirects the speaker's eyes toward the camera, frame by frame, on the first face found.
Original audio is copied back in. Repo: repos/gaze-correction-cam (WangWilly),
weights from its v0.1.1 release: weights/warping_model/flx/12/{L,R} + lm_feat/*.dat.
Best on a front-facing talking head; does nothing on frames with no face.
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent / "repos" / "gaze-correction-cam"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--backend", default="dlib", choices=["dlib", "mediapipe"])
    a = ap.parse_args()
    src, dst = Path(a.src).resolve(), Path(a.dst).resolve()

    os.chdir(REPO)  # the repo loads its yaml and weights by relative path
    sys.path.insert(0, str(REPO))
    import cv2
    from displayers.dis_single_window import SingleWindowGazeCorrector, DisplayConfig
    from displayers.face_predictor import create_face_predictor

    cap = cv2.VideoCapture(str(src))
    fps = cap.get(cv2.CAP_PROP_FPS) or 30
    w, h = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)), int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    app = SingleWindowGazeCorrector(
        face_predictor=create_face_predictor(a.backend),
        display_config=DisplayConfig(video_size=(w, h), face_detect_size=(w // 2, h // 2)),
    )

    tmp = Path(tempfile.mkdtemp()) / "v.mp4"
    out = cv2.VideoWriter(str(tmp), cv2.VideoWriter_fourcc(*"mp4v"), fps, (w, h))
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        out.write(app.process_frame(frame))
        i += 1
        if i % 30 == 0:
            print(f"\r{i}/{n} frames", end="", flush=True)
    cap.release()
    out.release()
    print(f"\r{i}/{n} frames")

    ff = shutil.which("ffmpeg") or "ffmpeg"
    dst.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ff, "-hide_banner", "-loglevel", "error", "-y", "-i", str(tmp), "-i", str(src),
                    "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-crf", "16", "-pix_fmt",
                    "yuv420p", "-c:a", "copy", "-shortest", str(dst)], check=True)
    shutil.rmtree(tmp.parent, ignore_errors=True)
    print(dst)


if __name__ == "__main__":
    main()

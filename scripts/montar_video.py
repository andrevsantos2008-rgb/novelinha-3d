"""Junta os frames PNG num vídeo MP4 com ffmpeg.

    python scripts/montar_video.py saida/teste/frames saida/teste/teste.mp4 --fps 24
"""
import argparse
import shutil
import subprocess
import sys


def main():
    p = argparse.ArgumentParser()
    p.add_argument("pasta_frames")
    p.add_argument("video")
    p.add_argument("--fps", type=int, default=24)
    a = p.parse_args()
    if not shutil.which("ffmpeg"):
        sys.exit("ffmpeg não encontrado. No Windows: winget install Gyan.FFmpeg")
    cmd = ["ffmpeg", "-y", "-framerate", str(a.fps), "-i", f"{a.pasta_frames}/frame_%04d.png",
           "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", a.video]
    subprocess.run(cmd, check=True)
    print(f"Vídeo salvo em {a.video}")


if __name__ == "__main__":
    main()

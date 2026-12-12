"""Fit the live Telegram clips (V08, V14) to their story narration: speed the screen action up to the narration length
(at most 2.6x; any extra time holds the last frame), add the narration and burned-in captions in the video's style.
Usage: python video_build/fit_live.py V08 V14
"""
import re, subprocess, sys, pathlib
import make_video as M
import make_video_v3 as V

FONT = "C\\:/Windows/Fonts/calibrib.ttf"
for sid in sys.argv[1:]:
    raw = V.OUT / f"{sid}_live_raw.mp4"
    src = V.OUT / f"{sid}.mp4"
    if not raw.exists(): src.replace(raw)
    text = V.PITCH[sid]
    wav = M.tts(sid, text); narr = M.wav_len(wav) + 1.4
    vid = float(re.search(r"Duration: (\d+):(\d+):([\d.]+)", subprocess.run([M.FF, "-i", str(raw)], capture_output=True, text=True).stderr).groups()[2]) \
        + 60 * int(re.search(r"Duration: (\d+):(\d+)", subprocess.run([M.FF, "-i", str(raw)], capture_output=True, text=True).stderr).group(2))
    speed = max(1.0, min(2.6, vid / narr)); out_len = max(narr, vid / speed)
    sents = re.findall(r"[^.!?]+[.!?]+", text) or [text]
    total = sum(len(s) for s in sents); t, filt = 0.4, []
    for i, s in enumerate(sents):
        d = (narr - 1.4) * len(s) / total
        tf = V.OUT / f"{sid}_cap{i}.txt"; tf.write_text(s.strip(), encoding="utf-8")
        filt.append(f"drawtext=fontfile='{FONT}':textfile='{tf.as_posix().replace(':', chr(92) + ':')}':fontsize=34:fontcolor=white:"
                    f"box=1:boxcolor=0x0B2E30@0.92:boxborderw=18:x=(w-text_w)/2:y=h-110:enable='between(t,{t:.2f},{t + d:.2f})'")
        t += d
    vf = f"setpts=PTS/{speed:.3f},tpad=stop_mode=clone:stop_duration=30," + ",".join(filt)
    subprocess.run([M.FF, "-y", "-loglevel", "error", "-i", str(raw), "-i", str(wav), "-filter_complex",
                    f"[0:v]{vf},fps=30,format=yuv420p[v];[1:a]adelay=400|400,apad,aresample=48000[a]", "-map", "[v]", "-map", "[a]",
                    "-t", f"{out_len:.2f}", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-c:a", "aac", "-b:a", "160k", "-ac", "2", str(src)], check=True)
    print(f"{sid}: live {vid:.1f}s x{speed:.2f} -> {out_len:.1f}s (narration {narr:.1f}s)")

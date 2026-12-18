import json, subprocess, os
m = json.load(open("/tmp/vid2/rec/meta.json"))
fr = m["frames"]; mk = m["marcas"]
os.makedirs("/tmp/vid2/clips", exist_ok=True)
DUR = [50, 65, 65, 60, 15, 25]
for i in range(6):
    a, b = mk[i][1], mk[i + 1][1]
    sel = [f for f in fr if a <= f[0] < b]
    prev = [f for f in fr if f[0] < a]
    if prev: sel = [(a, prev[-1][1])] + sel
    lines = []
    for j, (ts, fn) in enumerate(sel):
        nxt = sel[j + 1][0] if j + 1 < len(sel) else b
        lines.append(f"file '{fn}'\nduration {max(nxt - ts, 0.001):.4f}")
    lines.append(f"file '{sel[-1][1]}'")
    open(f"/tmp/vid2/clips/t{i+1}.txt", "w").write("\n".join(lines))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", f"/tmp/vid2/clips/t{i+1}.txt",
                    "-vf", "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p", "-t", str(DUR[i]),
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", f"/tmp/vid2/clips/t{i+1}.mp4"], check=True)
    print(i + 1, len(sel), "frames")

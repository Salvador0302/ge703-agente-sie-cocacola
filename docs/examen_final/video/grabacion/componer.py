import json, subprocess, sys
plan = json.load(open("/tmp/vid2/ov/plan.json"))
def componer(n, clip, out, ensayo):
    ins = ["-i", clip, "-loop", "1", "-i", f"/tmp/vid2/ov/low{n}.png"]
    fc = ["[1]format=rgba,fade=in:st=0.2:d=0.5:alpha=1[l]", "[0][l]overlay=0:0:shortest=1[v1]"]
    last, k = "v1", 2
    if n == 1:
        ins += ["-loop", "1", "-i", "/tmp/vid2/ov/titulo.png"]
        fc.append(f"[{k}]format=rgba,fade=out:st=4.4:d=0.8:alpha=1[t]"); fc.append(f"[{last}][t]overlay=0:0:shortest=1:enable='lt(t,5.3)'[v{k}]"); last = f"v{k}"; k += 1
    if ensayo:
        for (a, b, fn) in plan[str(n)]:
            ins += ["-i", fn]
            fc.append(f"[{last}][{k}]overlay=0:0:enable='between(t,{a},{b})'[v{k}]"); last = f"v{k}"; k += 1
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + ins + ["-filter_complex", ";".join(fc), "-map", f"[{last}]",
           "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", "-r", "30", out]
    subprocess.run(cmd, check=True)
if __name__ == "__main__":
    for n in map(int, sys.argv[1:]):
        for ens in (False, True):
            componer(n, f"/tmp/vid2/clips/t{n}.mp4", f"/tmp/vid2/clips/{'e' if ens else 'f'}{n}.mp4", ens)
        print("ok", n, flush=True)

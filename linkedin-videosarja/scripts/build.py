"""Viisasten joulukalenteri: raakavideo -> valmis LinkedIn-video (1080x1350).

Käyttö:  python3 build.py config.json

config.json:
{
  "n": 19,                                  # luukun numero (kickeriin)
  "title": "Älykkyyden jakauma",            # otsikko
  "src": "/polku/Luukku 19.mov",            # raakavideo
  "al": "al.json",                          # dpalign.py:n tulos (tekstityslohkot)
  "T0": 7.0, "END": 45.6,                   # leikkaus lähdevideon sekunteina
  "crop": [359, 40, 522, 560],              # x, y, w, h lähdevideosta (suhde 960:1030)
  "dir": "/työkansio",
  "out": "luukku_19_alykkyyden_jakauma.mp4",
  "overlay": {"frames": "fr/f%04d.png", "start": 9.8, "x": 100, "y": 330},   # valinnainen
  "cover": {"png": "cover_chart.png", "still": 27.0}                          # valinnainen
}
Aikaleimat overlay.start ja cover.still: overlay.start on valmiin videon aikaa
(0 = T0), cover.still on lähdevideon aikaa.
"""
import json, re, random, sys, subprocess, os

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "..", "assets")
BG, MASK = os.path.join(ASSETS, "bg.png"), os.path.join(ASSETS, "mask.png")
GRADE = "eq=saturation=0.86:contrast=1.04:brightness=0.01,colorbalance=bs=0.04:bm=0.02"
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-c:a", "aac", "-b:a", "160k", "-ar", "48000", "-ac", "1"]

HEAD = r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1350
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Inter SemiBold,52,&H00FFFFFF,&H00FFFFFF,&H00332418,&H90000000,0,0,0,0,100,100,0,0,1,3,2,2,110,110,120,1
Style: Kicker,Inter,26,&H30FFFFFF,&H30FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,6,0,1,0,0,8,40,40,62,1
Style: Title,Inter Light,66,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,1,0,1,0,0,8,40,40,108,1
Style: Draw,DejaVu Sans,10,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
Style: Flake,DejaVu Sans,30,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

def syl(t):
    return max(1, len(re.findall(r"[aeiouyäö]+", t.lower())) + len(re.findall(r"\d", t)) * 2)

def split(p, lim=56):
    if len(p) <= lim: return [p]
    parts = [q for q in re.split(r"(?<=,)\s+", p) if q]
    if len(parts) > 1:
        o = []
        for q in parts: o.extend(split(q, lim))
        return o
    w = p.split(); best = None
    for i in range(1, len(w)):
        d = abs(len(" ".join(w[:i])) - len(p) / 2) - (8 if w[i] in ("ja", "jota", "joissa", "tai", "mutta") else 0)
        if best is None or d < best[0]: best = (d, i)
    i = best[1]
    return split(" ".join(w[:i]), lim) + split(" ".join(w[i:]), lim)

def wrap(t, maxc=30):
    lines = [""]
    for x in t.split():
        if len(lines[-1]) + len(x) + 1 > maxc and lines[-1]: lines.append(x)
        else: lines[-1] = (lines[-1] + " " + x).strip()
    return r"\N".join(lines)

def ts(x):
    x = max(0, x); return f"0:{int(x//60):02d}:{x%60:05.2f}"

def title_events(n, title, dur, fade=True):
    f1, f2 = (r"{\fad(500,0)}", r"{\fad(700,0)}") if fade else ("", "")
    line = r"{\pos(490,206)\p1\1c&HFFFFFF&\1a&H70&" + (r"\fad(700,0)" if fade else "") + "}m 0 0 l 100 0 l 100 2 l 0 2{\\p0}"
    return [f"Dialogue: 3,{ts(0)},{ts(dur)},Kicker,,0,0,0,,{f1}VIISASTEN JOULUKALENTERI  ·  LUUKKU {n}",
            f"Dialogue: 3,{ts(0)},{ts(dur)},Title,,0,0,0,,{f2}{title}",
            f"Dialogue: 3,{ts(0)},{ts(dur)},Draw,,0,0,0,,{line}"]

def snow_events(dur):
    random.seed(7); E = []
    def flake(r):
        k = 0.5523 * r
        return f"m 0 {-r} b {k} {-r} {r} {-k} {r} 0 b {r} {k} {k} {r} 0 {r} b {-k} {r} {-r} {k} {-r} 0 b {-r} {-k} {-k} {-r} 0 {-r}"
    for _ in range(85):
        r = random.choice([2, 2, 3, 3, 4, 5, 6]); fall = random.uniform(9, 16) * (1.3 if r < 4 else 1.0)
        x0 = random.uniform(0, 1080); drift = random.uniform(-60, 60); phase = random.uniform(0, fall)
        a = random.choice(["30", "50", "70"]) if (x0 < 70 or x0 > 1010) else random.choice(["A8", "B8", "C8"])
        t = -phase
        while t < dur:
            s = max(t, 0); e = min(t + fall, dur)
            y0 = -20 + (s - t) / fall * 1390; y1 = -20 + (e - t) / fall * 1390
            xs = x0 + drift * (s - t) / fall; xe = x0 + drift * (e - t) / fall
            blur = r"\blur1" if r > 3 else r"\blur0.6"
            E.append(f"Dialogue: 1,{ts(s)},{ts(e)},Draw,,0,0,0,,{{\\move({xs:.0f},{y0:.0f},{xe:.0f},{y1:.0f})\\p1\\1c&HFFFFFF&\\1a&H{a}&\\bord0\\shad0{blur}}}{flake(r)}{{\\p0}}")
            t += fall
    for _ in range(10):
        size = random.randint(22, 40); fall = random.uniform(16, 24)
        x0 = random.choice([random.uniform(10, 45), random.uniform(1030, 1065)])
        phase = random.uniform(0, fall); t = -phase; rot = random.choice([-60, 60])
        while t < dur:
            s = max(t, 0); e = min(t + fall, dur)
            y0 = -40 + (s - t) / fall * 1430; y1 = -40 + (e - t) / fall * 1430
            E.append(f"Dialogue: 1,{ts(s)},{ts(e)},Flake,,0,0,0,,{{\\move({x0:.0f},{y0:.0f},{x0+20:.0f},{y1:.0f})\\fs{size}\\alpha&H80&\\blur0.5\\t(\\frz{rot})}}❄")
            t += fall
    return E

def cues_from(groups, T0, dur):
    cues = []
    for a, b, ps in groups:
        pieces = [x for p in ps for x in split(p)]
        merged = []
        for x in pieces:
            if merged and len(merged[-1]) + 1 + len(x) <= 40 and syl(merged[-1]) < 6: merged[-1] += " " + x
            else: merged.append(x)
        S = sum(syl(p) for p in merged); cur = a
        for p in merged:
            d = (b - a) * syl(p) / S; cues.append([cur - T0, cur + d - T0, p]); cur += d
    for i in range(len(cues) - 1):
        if cues[i + 1][0] - cues[i][1] < 1.0: cues[i][1] = cues[i + 1][0]
    cues[-1][1] = min(cues[-1][1] + 0.6, dur - 0.1)
    return cues

def run(args, cwd):
    subprocess.run(["ffmpeg", "-v", "error", "-y"] + args, cwd=cwd, check=True)

def main(cfgpath):
    cfg = json.load(open(cfgpath))
    W = cfg["dir"]; T0, END = cfg["T0"], cfg["END"]; DUR = END - T0
    cx, cy, cw, ch = cfg["crop"]
    groups = json.load(open(os.path.join(W, cfg["al"])))
    cues = cues_from(groups, T0, DUR)
    ov, cover = cfg.get("overlay"), cfg.get("cover")
    E = title_events(cfg["n"], cfg["title"], DUR, fade=not cover)
    E += [f"Dialogue: 2,{ts(c[0])},{ts(c[1])},Sub,,0,0,0,,{wrap(c[2])}" for c in cues]
    E += snow_events(DUR)
    open(os.path.join(W, "subs.ass"), "w").write(HEAD + "\n".join(E) + "\n")
    for c in cues: print(f"{c[0]:6.2f} {c[1]:6.2f}  {c[2]}")

    vid = f"crop={cw}:{ch}:{cx}:{cy},scale=960:1030:flags=lanczos,{GRADE},format=rgba"
    fin = "" if cover else "fade=t=in:st=0:d=0.5,"
    ain = "" if cover else "afade=t=in:d=0.3,"
    fg = [f"[0:v]trim=start={T0}:end={END},setpts=PTS-STARTPTS,fps=30,{vid}[v]",
          "[2:v]format=gray[m];[v][m]alphamerge[vm]",
          "[1:v]loop=-1:1,fps=30,format=rgba[bg]",
          "[bg][vm]overlay=60:260:shortest=1[base]"]
    inputs = ["-i", cfg["src"], "-i", BG, "-i", MASK]
    last = "base"
    if ov:
        inputs += ["-framerate", "30", "-i", ov["frames"]]
        fg.append(f"[3:v]format=rgba,setpts=PTS+{ov['start']}/TB[ch]")
        fg.append(f"[base][ch]overlay={ov.get('x',100)}:{ov.get('y',330)}:eof_action=pass[ovl]"); last = "ovl"
    fg.append(f"[{last}]ass=subs.ass,{fin}fade=t=out:st={DUR-0.5:.2f}:d=0.5,format=yuv420p[out]")
    fg.append(f"[0:a]atrim=start={T0}:end={END},asetpts=PTS-STARTPTS,highpass=f=80,afftdn=nf=-45,"
              f"loudnorm=I=-16:TP=-1.5:LRA=11,{ain}afade=t=out:st={DUR-0.4:.2f}:d=0.4[aout]")
    open(os.path.join(W, "fg.txt"), "w").write(";\n".join(fg))
    main_out = "main.mp4" if cover else cfg["out"]
    run(inputs + ["-filter_complex_script", "fg.txt", "-map", "[out]", "-map", "[aout]"] + ENC + ["-movflags", "+faststart", main_out], W)

    if cover:
        open(os.path.join(W, "cover.ass"), "w").write(HEAD + "\n".join(title_events(cfg["n"], cfg["title"], 1.5, fade=False) + snow_events(1.5)) + "\n")
        st = cover["still"]
        fgc = [f"[0:v]trim=start={st}:end={st+0.04},setpts=PTS-STARTPTS,{vid},loop=45:1:0,fps=30[v]",
               "[2:v]format=gray[m];[v][m]alphamerge[vm]",
               "[1:v]loop=-1:1,fps=30,format=rgba[bg]",
               "[3:v]format=rgba,loop=-1:1,fps=30[ch]",
               f"[bg][vm]overlay=60:260:shortest=1[base];[base][ch]overlay={ov.get('x',100) if ov else 100}:{ov.get('y',330) if ov else 330}:shortest=1,ass=cover.ass,trim=duration=1.5,format=yuv420p[out]"]
        open(os.path.join(W, "fgc.txt"), "w").write(";\n".join(fgc))
        run(["-i", cfg["src"], "-i", BG, "-i", MASK, "-i", cover["png"], "-f", "lavfi", "-t", "1.5", "-i", "anullsrc=r=48000:cl=mono",
             "-filter_complex_script", "fgc.txt", "-map", "[out]", "-map", "4:a"] + ENC + ["-t", "1.5", "cover.mp4"], W)
        open(os.path.join(W, "list.txt"), "w").write("file 'cover.mp4'\nfile 'main.mp4'\n")
        run(["-f", "concat", "-i", "list.txt", "-c", "copy", "-movflags", "+faststart", cfg["out"]], W)

    for t in (0.5, DUR / 2, DUR - 1):
        run(["-ss", f"{t:.2f}", "-i", cfg["out"], "-frames:v", "1", "-vf", "scale=360:-1", f"chk_{t:.0f}.jpg"], W)
    print("valmis:", os.path.join(W, cfg["out"]))

if __name__ == "__main__":
    main(sys.argv[1])

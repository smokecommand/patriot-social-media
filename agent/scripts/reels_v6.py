import os, sys, subprocess
from PIL import Image, ImageDraw, ImageOps, ImageFilter, ImageEnhance
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "reels_v2.py")).read().split('R = "/home/user/patriot-social"')[0]
exec(compile(src, "reels_v2_helpers", "exec"), globals())
OUT = "/home/user/patriot-social/reels_v5"; os.makedirs(OUT, exist_ok=True)
T = os.path.join(D, "tree")
def prep(fn):
    im = ImageOps.exif_transpose(Image.open(os.path.join(T, fn))).convert("RGB")   # re-saved = EXIF stripped
    im = ImageOps.autocontrast(im, cutoff=0.3)                                      # light touch only
    base = fn.rsplit(".", 1)[0]; im.save(os.path.join(M, "tree_" + base + ".jpg"), quality=95)
    return dict(photo=im, end="tree_" + base + ".jpg")

def frame_crop(im, fx, z, W=1080, H=1920):
    sc = H / im.height * z
    big = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    cx = int(fx * big.width); x = min(max(0, cx - W // 2), big.width - W); y = (big.height - H) // 2
    return big.crop((x, y, x + W, y + H))

# text shade: clear over the top half, darkening only behind the text at the bottom
_SH = Image.new("RGBA", (1080, 1920)); _d = ImageDraw.Draw(_SH)
for yy in range(1920):
    a_ = 0 if yy < 820 else min(0.88, (yy - 820) / 500 * 0.88)
    _d.line([(0, yy), (1080, yy)], fill=NAVY + (int(255 * a_),))

slides = [
    dict(fx=0.33, f="t4_backyard-tree-down.png", kicker="NOT EVERY JOB IS A PIPE", title="STORM DAMAGE", body="A big tree came down.", secs=2.7),
    dict(fx=0.62, f="t5_tree-on-house-street.png", kicker="RIGHT ONTO", title="THE HOUSE", body="The whole trunk on the roof.", secs=2.6),
    dict(fx=0.55, f="t6c_house-gable-tree-cropped.png", kicker="FRONT TO BACK", title="ROOF\nCRUSHED", body="Branches across the whole roofline.", secs=2.6),
    dict(fx=0.42, f="t7_side-tree-on-roof.png", kicker="EAVES TORN OFF", title="WALLS\nEXPOSED", body="Wide open to the next rain.", secs=2.6),
    dict(fx=0.45, f="t8_attic-leaves-through-roof.png", kicker="INSIDE THE ATTIC", title="THE TREE\nCAME THROUGH", body="Leaves where the roof should be.", secs=2.6),
    dict(fx=0.4, f="t1_tree-through-roof-attic.jpg", kicker="RAFTERS", title="SNAPPED", body="Decking and framing in pieces.", secs=2.6),
    dict(fx=0.5, f="t3_roof-hole-sky.jpg", kicker="OPEN TO", title="THE SKY", body="Rain goes straight into the house.", secs=2.6),
    dict(fx=0.45, f="t2_attic-debris-wide.jpg", kicker="THAT'S WHERE WE COME IN", title="WE DRY IT.\nTHEN WE REBUILD IT.", tsize=80, body="Mitigation and reconstruction.\nOne team, start to finish.", secs=3.4),
]
for s in slides: s.update(prep(s.pop("f"))); s["y"] = 1300
END_BG = slides[-1]["end"]
def enhance(name): return os.path.join(M, name)      # no extra filtering on the end-card backdrop either

def render_reel(name, slides, FPS=30, outdir=OUT):
    W, H = 1080, 1920
    small = logo(220)
    fd = os.path.join(D, "frames_" + name); os.makedirs(fd, exist_ok=True)
    for f_ in os.listdir(fd): os.remove(os.path.join(fd, f_))
    n = 0
    for s in slides:
        N = int(s.get("secs", 3) * FPS)
        for i in range(N):
            p = i / N
            fr = frame_crop(s["photo"], s["fx"], 1.0 + 0.08 * p).convert("RGBA")
            fr = Image.alpha_composite(fr, _SH)
            a = min(1, i / 8); c = lambda col: col + (int(255 * a),)
            t = Image.new("RGBA", (W, H)); td = ImageDraw.Draw(t)
            y = s["y"]
            if s.get("kicker"): td.text((90, y - 90), s["kicker"], font=F(FBOLD, 46), fill=c(GOLD))
            td.rectangle([90, y - 25, 250, y - 13], fill=c(GOLD))
            yy = y; ts = s.get("tsize", 104)
            for line in s["title"].split("\n"):
                td.text((90, yy), line, font=F(FB, ts), fill=c(WHITE)); yy += int(ts * 1.1)
            yy += 30
            for line in s.get("body", "").split("\n"):
                if line: td.text((90, yy), line, font=F(FBOLD, 50), fill=c(WHITE)); yy += 68
            fr = Image.alpha_composite(fr, t); fr.alpha_composite(small, (70, 90))
            fr.convert("RGB").save(f"{fd}/{n:05d}.jpg", quality=92); n += 1
    ec = end_card()
    for i in range(int(3 * FPS)):
        ec.save(f"{fd}/{n:05d}.jpg", quality=92); n += 1
    out = f"{outdir}/{name}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{fd}/%05d.jpg",
                    "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", out], check=True)
def end_card(W=1080, H=1920, bgname=None):
    bg = cover(Image.open(enhance(bgname or END_BG)), W, H).filter(ImageFilter.GaussianBlur(14))
    fr = shade(bg, 0.82, 0.92); d = ImageDraw.Draw(fr)
    lg = logo(620); fr.alpha_composite(lg, ((W - lg.width) // 2, 230))
    ctext(d, 870, "TREE OR STORM DAMAGE?", F(FB, 66), WHITE, W); ctext(d, 955, "DRY IT. REBUILD IT.", F(FB, 96), GOLD, W)
    ctext(d, 1130, "One team, start to finish · 24/7", F(FMED, 42), WHITE, W)
    ctext(d, 1290, "346.688.9124", F(FB, 110), WHITE, W)
    ctext(d, 1460, "Father & son owned · Manvel, TX", F(FMED, 38), WHITE, W)
    return fr.convert("RGB")
name = "09-storm-tree-damage-fullscreen"
render_reel(name, slides, outdir=OUT)
v = os.path.join(OUT, name + ".mp4"); beat = "/home/user/patriot-social/patriot-reel-beat-60s-loop.mp3"
d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v],capture_output=True,text=True).stdout)
o = v[:-4] + "_s.mp4"
subprocess.run(["ffmpeg","-loglevel","error","-y","-i",v,"-i",beat,"-map","0:v","-map","1:a","-c:v","copy","-af",f"afade=t=out:st={max(0,d-1.6)}:d=1.6","-c:a","aac","-b:a","192k","-t",str(d),"-movflags","+faststart",o],check=True)
os.replace(o, v); print(v, d)

import os, sys, subprocess
from PIL import Image, ImageDraw, ImageOps, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(D, "reels_v6.py")).read().split("slides = [")[0]
exec(compile(src, "v6_helpers", "exec"), globals())
v6 = open(os.path.join(D, "reels_v6.py")).read()
exec(compile("def enhance(name)" + v6.split("def enhance(name)")[1].split('name = "09')[0], "v6_render", "exec"), globals())
OUT = "/home/user/patriot-social/reels_v7"; os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(D, "new1219"); KEEP = "/home/user/patriot-social/photos/oct2024-jobs"; os.makedirs(KEEP, exist_ok=True)
def prep(code):
    im = ImageOps.exif_transpose(Image.open(os.path.join(SRC, code + ".jpg"))).convert("RGB")
    im.save(os.path.join(KEEP, code + ".jpg"), quality=95)          # EXIF-stripped original
    im = ImageOps.autocontrast(im, cutoff=0.3)
    im.save(os.path.join(M, "oct24_" + code + ".jpg"), quality=95)
    return dict(photo=im, end="oct24_" + code + ".jpg")
def fit(d, text, size, W=1080, maxw=960):
    while d.textlength(text, font=F(FB, size)) > maxw: size -= 2
    return F(FB, size)
def make_end(q, big, sub):
    def ec(W=1080, H=1920, bgname=None):
        bg = cover(Image.open(enhance(bgname or END_BG)), W, H).filter(ImageFilter.GaussianBlur(14))
        fr = shade(bg, 0.82, 0.92); d = ImageDraw.Draw(fr)
        lg = logo(620); fr.alpha_composite(lg, ((W - lg.width) // 2, 230))
        ctext(d, 870, q, fit(d, q, 66), WHITE, W); ctext(d, 955, big, fit(d, big, 96), GOLD, W)
        ctext(d, 1130, sub, F(FMED, 42), WHITE, W)
        ctext(d, 1290, "346.688.9124", F(FB, 110), WHITE, W)
        ctext(d, 1460, "Father & son owned · Manvel, TX", F(FMED, 38), WHITE, W)
        return fr.convert("RGB")
    return ec
REELS = {
 "10-flood-cuts-bedroom": (["FLOODED HOME?", "CUT IT. DRY IT.", "Then we rebuild it · 24/7"], [
    dict(c="B14", fx=0.5, kicker="FLOODED BEDROOM", title="WET\nDRYWALL", body="Water wicks up the walls fast."),
    dict(c="B13", fx=0.5, kicker="SO WE", title="FLOOD\nCUT", body="Wet drywall cut out."),
    dict(c="B15", fx=0.45, kicker="NOTHING HIDDEN", title="OPEN TO\nTHE STUDS", body="Now the walls can dry.")]),
 "11-water-on-hardwood": (["WATER ON HARDWOOD?", "DON'T WAIT ON IT.", "Fast drying protects your floors · 24/7"], [
    dict(c="B02", fx=0.5, kicker="SEE THAT DARK SPOT?", title="WATER IN\nTHE WOOD", body="Hardwood soaks it up."),
    dict(c="B07", fx=0.5, kicker="DOORS OFF", title="WALLS\nOPENED", body="Moisture can't hide behind drywall."),
    dict(c="B03", fx=0.0, kicker="EVERY ROOM", title="CHECKED", body="We meter the floors and walls.")]),
 "12-tile-and-block-walls": (["WATER IN THE WALLS?", "OPEN IT. DRY IT.", "Then we put it back together · 24/7"], [
    dict(c="D00", fx=0.4, kicker="TILE FLOORS, BLOCK WALLS", title="WATER STILL\nGETS IN", body="Drywall and baseboards soak it up."),
    dict(c="D04", fx=0.5, kicker="FLOOD CUT", title="ALL THE WAY\nAROUND", body="Wet drywall out, wall by wall."),
    dict(c="D05", fx=0.55, kicker="VANITY PULLED", title="READY\nTO DRY", body="Next step: rebuild.")]),
 "13-contents-covered": (["FLOODED HOME?", "WE COVER YOUR STUFF.", "Then we dry the house · 24/7"], [
    dict(c="A01", fx=0.5, kicker="FURNITURE", title="UP OFF\nTHE FLOOR", body="Moved before the walls come open."),
    dict(c="A02", fx=1.0, kicker="WRAPPED IN", title="PLASTIC", body="Kept clean from the dust."),
    dict(c="A04", fx=0.45, kicker="THEN", title="FLOOD\nCUTS", body="Wet drywall out, walls drying.")]),
 "14-high-flood-cuts": (["HIGH WATER?", "CUT HIGH. DRY RIGHT.", "Then we rebuild it · 24/7"], [
    dict(c="C08", fx=0.5, kicker="CUT ABOVE", title="THE WATER\nLINE", body="Four feet up in this house."),
    dict(c="C03", fx=0.5, kicker="EVERY WALL", title="OPENED", body="Room after room."),
    dict(c="C02", fx=0.5, kicker="AROUND EVERY", title="DOOR", body="Trim off, studs open to dry.")]),
}
beat = "/home/user/patriot-social/patriot-reel-beat-60s-loop.mp3"
for name in (sys.argv[1:] or REELS):
    endtxt, sl = REELS[name]
    for s in sl:
        s.update(prep(s.pop("c"))); s["y"] = 1300; s["secs"] = 3.2
    END_BG = sl[-1]["end"]; end_card = make_end(*endtxt)
    render_reel(name, sl, outdir=OUT)
    v = os.path.join(OUT, name + ".mp4")
    d = float(subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",v],capture_output=True,text=True).stdout)
    o = v[:-4] + "_s.mp4"
    subprocess.run(["ffmpeg","-loglevel","error","-y","-i",v,"-i",beat,"-map","0:v","-map","1:a","-c:v","copy","-af",f"afade=t=out:st={max(0,d-1.6)}:d=1.6","-c:a","aac","-b:a","192k","-t",str(d),"-movflags","+faststart",o],check=True)
    os.replace(o, v); print(v, round(d,1))

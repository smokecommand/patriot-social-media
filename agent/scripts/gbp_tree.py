import os
D = "/tmp/claude-0/s/069483278033/scratchpad"; __file__ = os.path.join(D, "make_gbp.py")
src = open(__file__).read().split("posts = [")[0]
exec(compile(src, "gbp", "exec"))
PH = "/home/user/patriot-social/photos/tree-job-2026-12"
def load(ref):   # light touch only (owner: don't over-filter)
    return ImageOps.autocontrast(Image.open(os.path.join(PH, ref)).convert("RGB"), cutoff=0.3)
p = card(11, "tree-storm-damage-reconstruction-houston", "02_tree-fell-on-house.jpg", "TREE & STORM DAMAGE", "Tree on the house?\nWe dry it. Rebuild it.", 0.35)
print(p)

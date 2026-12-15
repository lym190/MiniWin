import os
from PIL import Image, ImageDraw
import numpy as np
from rembg import remove, new_session

d = "app/src/main/res/drawable"
os.makedirs(d, exist_ok=True)

sess = new_session("isnet-anime")
files = [
    ("nl1.png", "pet_nl1.png"),
    ("nl2.png", "pet_nl2.png"),
    ("nl3.png", "pet_nl3.png"),
    ("df1.png", "pet_df1.png"),
    ("df2.png", "pet_df2.png"),
    ("df3.png", "pet_df3.png"),
]

for src, dst in files:
    if not os.path.exists(src):
        continue
    im = Image.open(src).convert("RGBA")
    arr = np.array(im.convert("RGB"))
    m = arr.min(axis=2) < 245
    rs = np.where(m.mean(axis=1) > 0.05)[0]
    cs = np.where(m.mean(axis=0) > 0.05)[0]
    if len(rs) and len(cs):
        im = im.crop((cs[0], rs[0], cs[-1] + 1, rs[-1] + 1))
    out = remove(im, session=sess)
    bb = out.getbbox()
    if bb:
        out = out.crop(bb)
    out.thumbnail((512, 512))
    out.save(d + "/" + dst)

compat = [
    ("pet_nl1.png", "pet1.png"),
    ("pet_df2.png", "pet2.png"),
    ("pet_df1.png", "pet3.png"),
    ("pet_df3.png", "pet4.png"),
]

for src, dst in compat:
    p = d + "/" + src
    if os.path.exists(p):
        Image.open(p).save(d + "/" + dst)

icon_src = None
for name in ["icon.png", "Icon.png", "df2.png", "df1.png", "nl1.png"]:
    if os.path.exists(name):
        icon_src = name
        break

if icon_src:
    im = Image.open(icon_src).convert("RGBA")
    w, h = im.size
    s = min(w, h)
    im = im.crop(((w - s) // 2, (h - s) // 2, (w + s) // 2, (h + s) // 2)).resize((512, 512))
    mask = Image.new("L", (512, 512), 0)
    ImageDraw.Draw(mask).ellipse((24, 24, 488, 488), fill=255)
    base = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    base.paste(im, (0, 0), mask)
    ov = Image.new("RGBA", (512, 512), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    dr.ellipse((16, 16, 496, 496), fill=(62, 34, 102, 95), outline=(190, 160, 255, 180), width=10)
    dr.arc((28, 28, 484, 484), 200, 320, fill=(255, 255, 255, 170), width=8)
    Image.alpha_composite(base, ov).save(d + "/ic_pet.png")
else:
    im = Image.new("RGBA", (512, 512), (62, 34, 102, 255))
    ImageDraw.Draw(im).ellipse((32, 32, 480, 480), fill=(79, 140, 255, 255))
    im.save(d + "/ic_pet.png")

if os.path.exists(d + "/ic_pet.xml"):
    os.remove(d + "/ic_pet.xml")

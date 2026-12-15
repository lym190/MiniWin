import os
from PIL import Image
import numpy as np
from rembg import remove, new_session

os.makedirs("app/src/main/res/drawable", exist_ok=True)
sess = new_session("isnet-anime")
files = [("peach.jpg", "pet1.png"), ("silly.png", "pet2.png"), ("crimson.png", "pet3.png"), ("neon.png", "pet4.png")]
for src, dst in files:
    if not os.path.exists(src):
        continue
    im = Image.open(src).convert("RGBA")
    if src == "neon.png":
        w, h = im.size
        im = im.crop((0, int(h * 0.28), w, int(h * 0.68)))
    arr = np.array(im.convert("RGB"))
    mask = arr.max(axis=2) > 28
    rows = np.where(mask.mean(axis=1) > 0.08)[0]
    cols = np.where(mask.mean(axis=0) > 0.08)[0]
    if len(rows) and len(cols):
        im = im.crop((cols[0], rows[0], cols[-1] + 1, rows[-1] + 1))
    out = remove(im, session=sess)
    bbox = out.getbbox()
    if bbox:
        out = out.crop(bbox)
    out.thumbnail((512, 512))
    out.save("app/src/main/res/drawable/" + dst)

p1 = "app/src/main/java/com/local/miniwin/PetView.kt"
s1 = open(p1).read()
s1 = s1.replace("handler.post(tick)", "")
s1 = s1.replace("    override fun onDetachedFromWindow", "    init { handler.post(tick) }\n    override fun onDetachedFromWindow")
open(p1, "w").write(s1)

p2 = "app/src/main/java/com/local/miniwin/MainActivity.kt"
s2 = open(p2).read()
pos = s2.find("val startBtn")
if pos != -1:
    idx = s2.rfind("\n", 0, pos) + 1
    lines = [
        '        val startBtn = Button(this).apply {',
        '            text = "\u542f\u52a8\u684c\u5ba0"; textSize = 18f',
        '            setPadding(0, 32, 0, 0)',
        '        }',
        '        val stopBtn = Button(this).apply { text = "\u5173\u95ed\u684c\u5ba0"; textSize = 18f }',
        '        startBtn.setOnClickListener {',
        '            if (!Settings.canDrawOverlays(this)) {',
        '                pendingStart = true',
        '                startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))',
        '            } else {',
        '                startPet()',
        '                status.text = "\u72b6\u6001\uff1a\u684c\u5ba0\u8fd0\u884c\u4e2d"',
        '                Toast.makeText(this, "\u5df2\u542f\u52a8\uff0c\u56de\u5230\u684c\u9762\u67e5\u770b", Toast.LENGTH_SHORT).show()',
        '            }',
        '        }',
        '        stopBtn.setOnClickListener {',
        '            stopService(Intent(this, PetService::class.java))',
        '            status.text = "\u72b6\u6001\uff1a\u672a\u542f\u52a8"',
        '            Toast.makeText(this, "\u684c\u5ba0\u5df2\u5173\u95ed", Toast.LENGTH_SHORT).show()',
        '        }',
        '        ll.addView(title); ll.addView(status); ll.addView(skinTitle)',
        '        ll.addView(row1); ll.addView(row2)',
        '        ll.addView(startBtn); ll.addView(stopBtn)',
        '        setContentView(ll)',
        '    }',
        '}'
    ]
    open(p2, "w").write(s2[:idx] + "\n".join(lines) + "\n")

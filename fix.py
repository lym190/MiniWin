import os
from PIL import Image
import numpy as np
from rembg import remove, new_session

os.makedirs("app/src/main/res/drawable", exist_ok=True)
sess = new_session("isnet-anime")
files = [
    ("peach.jpg", "pet1.png"),
    ("silly.png", "pet2.png"),
    ("crimson.png", "pet3.png"),
    ("neon.png", "pet4.png"),
]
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
if "init { handler.post(tick) }" not in s1:
    s1 = s1.replace("handler.post(tick)", "")
    s1 = s1.replace("    override fun onDetachedFromWindow", "    init { handler.post(tick) }\n    override fun onDetachedFromWindow")
    open(p1, "w").write(s1)

p2 = "app/src/main/java/com/local/miniwin/MainActivity.kt"
lines = [
    'package com.local.miniwin',
    '',
    'import android.app.Activity',
    'import android.content.Context',
    'import android.content.Intent',
    'import android.graphics.Color',
    'import android.net.Uri',
    'import android.os.Bundle',
    'import android.provider.Settings',
    'import android.view.Gravity',
    'import android.widget.Button',
    'import android.widget.EditText',
    'import android.widget.LinearLayout',
    'import android.widget.TextView',
    'import android.widget.Toast',
    '',
    'class MainActivity : Activity() {',
    '    private val skins = listOf("\\u871c\\u6843\\u5fae\\u91ba", "\\u5446\\u840c\\u5931\\u63a7", "\\u6697\\u591c\\u90aa\\u9b45", "\\u9713\\u8679\\u6bd2\\u836f")',
    '    private var sel = 0',
    '    private lateinit var prefs: android.content.SharedPreferences',
    '    private var pending = false',
    '',
    '    override fun onCreate(b: Bundle?) {',
    '        super.onCreate(b)',
    '        prefs = getSharedPreferences("pet", Context.MODE_PRIVATE)',
    '        sel = prefs.getInt("skin", 0)',
    '        if (prefs.getBoolean("unlocked", false)) showPanel() else showLogin()',
    '    }',
    '',
    '    override fun onResume() {',
    '        super.onResume()',
    '        if (pending && Settings.canDrawOverlays(this)) {',
    '            pending = false',
    '            startPet()',
    '        }',
    '    }',
    '',
    '    private fun startPet() {',
    '        prefs.edit().putInt("skin", sel).apply()',
    '        startForegroundService(Intent(this, PetService::class.java))',
    '    }',
    '',
    '    private fun showLogin() {',
    '        val ll = LinearLayout(this).apply {',
    '            orientation = LinearLayout.VERTICAL',
    '            gravity = Gravity.CENTER',
    '            setPadding(64, 64, 64, 64)',
    '            setBackgroundColor(Color.parseColor("#F5F7FF"))',
    '        }',
    '        val t = TextView(this).apply { text = "\\u684c\\u5ba0"; textSize = 30f; gravity = Gravity.CENTER }',
    '        val et = EditText(this).apply { hint = "\\u8f93\\u5165\\u5361\\u5bc6 7777"; gravity = Gravity.CENTER }',
    '        val btn = Button(this).apply { text = "\\u8fdb\\u5165" }',
    '        btn.setOnClickListener {',
    '            if (et.text.toString().trim() == "7777") {',
    '                prefs.edit().putBoolean("unlocked", true).apply()',
    '                showPanel()',
    '            } else {',
    '                Toast.makeText(this, "\\u5361\\u5bc6\\u9519\\u8bef 7777", Toast.LENGTH_SHORT).show()',
    '            }',
    '        }',
    '        ll.addView(t); ll.addView(et); ll.addView(btn)',
    '        setContentView(ll)',
    '    }',
    '',
    '    private fun showPanel() {',
    '        val ll = LinearLayout(this).apply {',
    '            orientation = LinearLayout.VERTICAL',
    '            setPadding(40, 80, 40, 40)',
    '            setBackgroundColor(Color.parseColor("#F5F7FF"))',
    '        }',
    '        val title = TextView(this).apply { text = "\\u63a7\\u5236\\u53f0"; textSize = 24f; gravity = Gravity.CENTER }',
    '        val status = TextView(this).apply { text = if (PetService.running) "\\u8fd0\\u884c\\u4e2d" else "\\u672a\\u542f\\u52a8"; gravity = Gravity.CENTER }',
    '        val row1 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }',
    '        val row2 = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }',
    '        val btns = mutableListOf<Button>()',
    '        for (i in 0..3) {',
    '            val b = Button(this).apply {',
    '                text = skins[i]',
    '                textSize = 13f',
    '                alpha = if (i == sel) 1f else 0.5f',
    '                setOnClickListener {',
    '                    sel = i',
    '                    prefs.edit().putInt("skin", i).apply()',
    '                    btns.forEachIndexed { idx, bb -> bb.alpha = if (idx == i) 1f else 0.5f }',
    '                    if (PetService.running) PetService.switchSkin = i',
    '                }',
    '            }',
    '            btns.add(b)',
    '            if (i < 2) row1.addView(b) else row2.addView(b)',
    '        }',
    '        val startBtn = Button(this).apply { text = "\\u542f\\u52a8\\u684c\\u5ba0" }',
    '        val stopBtn = Button(this).apply { text = "\\u5173\\u95ed\\u684c\\u5ba0" }',
    '        startBtn.setOnClickListener {',
    '            if (!Settings.canDrawOverlays(this)) {',
    '                pending = true',
    '                startActivity(Intent(Settings.ACTION_MANAGE_OVERLAY_PERMISSION, Uri.parse("package:$packageName")))',
    '            } else {',
    '                startPet()',
    '                status.text = "\\u8fd0\\u884c\\u4e2d"',
    '            }',
    '        }',
    '        stopBtn.setOnClickListener {',
    '            stopService(Intent(this, PetService::class.java))',
    '            status.text = "\\u672a\\u542f\\u52a8"',
    '        }',
    '        ll.addView(title); ll.addView(status)',
    '        ll.addView(row1); ll.addView(row2)',
    '        ll.addView(startBtn); ll.addView(stopBtn)',
    '        setContentView(ll)',
    '    }',
    '}',
]
open(p2, "w").write("\n".join(lines) + "\n")

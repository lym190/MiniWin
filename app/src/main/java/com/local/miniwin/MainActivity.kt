package com.local.miniwin

import android.app.Activity
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import android.view.Gravity
import android.widget.Button
import android.widget.EditText
import android.widget.LinearLayout
import android.widget.TextView
import android.widget.Toast

class MainActivity : Activity() {
    private val validKeys = listOf("7777", "8888", "6666")
    private val skins = listOf("蜜桃微醺", "呆萌失控", "暗夜邪魅", "霓虹毒药")
    private var selSkin = 0
    private lateinit var prefs: android.content.SharedPreferences
    private var pendingStart = false

    override fun onCreate(b: Bundle?) {
        super.onCreate(b)
        prefs = getSharedPreferences("pet", Context.MODE_PRIVATE)
        selSkin = prefs.getInt("skin", 0)
        if (prefs.getBoolean("unlocked", false)) showPanel() else showLogin()
    }

    override fun onResume() {
        super.onResume()
        if (pendingStart && Settings.canDrawOverlays(this)) {
            pendingStart = false
            startPet()
        }
    }

    private fun startPet() {
        prefs.edit().putInt("skin", selSkin).apply()
        startForegroundService(Intent(this, PetService::class.java))
    }

    private fun showLogin() {
        val ll = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER
            setPadding(64, 64, 64, 64)
            setBackgroundColor(0xFFF5F7FF.toInt())
        }
        val title = TextView(this).apply {
            text = "小挂件"; textSize = 32f
            setTextColor(0xFF2B2B2B.toInt()); gravity = Gravity.CENTER
        }
        val sub = TextView(this).apply {
            text = "输入卡密开启"; textSize = 16f
            setTextColor(0xFF888888.toInt()); gravity = Gravity.CENTER
            setPadding(0, 16, 0, 48)
        }
        val et = EditText(this).apply {
            hint = "请输入卡密"; textSize = 18f; gravity = Gravity.CENTER
            setBackgroundColor(Color.WHITE); setPadding(24, 24, 24, 24)
        }
        val btn = Button(this).apply { text = "进入"; textSize = 18f }
        val tip = TextView(this).apply {
            text = "演示卡密：7777"; textSize = 13f
            setTextColor(0xFFAAAAAA.toInt()); gravity = Gravity.CENTER
            setPadding(0, 24, 0, 0)
        }
        btn.setOnClickListener {
            if (et.text.toString().trim() in validKeys) {
                prefs.edit().putBoolean("unlocked", true).apply()
                showPanel()
            } else {
                Toast.makeText(this, "卡密错误，试试 7777", Toast.LENGTH_SHORT).show()
            }
        }
        ll.addView(title); ll.addView(sub); ll.addView(et); ll.addView(btn); ll.addView(tip)
        setContentView(ll)
    }

    private fun showPanel() {
        val ll = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            setPadding(48, 100, 48, 48)
            setBackgroundColor(0xFFF5F7FF.toInt())
        }
        val title = TextView(this).apply {
            text = "小挂件控制台"; textSize = 26f
            setTextColor(0xFF2B2B2B.toInt()); gravity = Gravity.CENTER
            setPadding(0, 0, 0, 16)
        }
        val status = TextView(this).apply {
            text = if (PetService.running) "状态：桌宠运行中" else "状态：未启动"
            textSize = 15f; setTextColor(0xFF666666.toInt()); gravity = Gravity.CENTER
            setPadding(0, 0, 0, 24)
        }
        val skinTitle = TextView(this).apply {
            text = "选择桌宠模样："; textSize = 16f
            setTextColor(0xFF333333.toInt()); setPadding(0, 0, 0, 12)
        }
        val skinRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        val skinBtns = mutableListOf<Button>()
        skins.forEachIndexed { i, name ->
            val b = Button(this).apply {
                text = name; textSize = 13f
                setOnClickListener {
                    selSkin = i
                    skinBtns.forEachIndexed { idx, btn -> btn.alpha = if (idx == i) 1f else 0.5f }
                    if (PetService.running) {
                        prefs.edit().putInt("skin", i).apply()
                        PetService.switchSkin = i
                    }
                }
            }
            b.alpha = if (i == selSkin) 1f else 0.5f
            skinBtns.add(b)
            skinRow.addView(b)
        }
        val startBtn = Button(this).apply {
            text = "启动桌宠"; text

package com.local.miniwin

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.Service
import android.content.Intent
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.IBinder
import android.view.Gravity
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView

class PetService : Service() {
    companion object {
        @JvmStatic var running = false
        @JvmStatic var switchSkin = -1
    }

    private lateinit var wm: WindowManager
    private var pet: PetView? = null
    private var island: LinearLayout? = null
    private var islandShowing = false
    private var skin = 0

    override fun onCreate() {
        super.onCreate()
        running = true
        skin = getSharedPreferences("pet", MODE_PRIVATE).getInt("skin", 0)
        wm = getSystemService(WINDOW_SERVICE) as WindowManager
        val ch = "pet"
        getSystemService(NotificationManager::class.java).createNotificationChannel(
            NotificationChannel(ch, "桌宠", NotificationManager.IMPORTANCE_MIN)
        )
        startForeground(1, Notification.Builder(this, ch)
            .setContentTitle("桌宠运行中")
            .setSmallIcon(android.R.drawable.ic_menu_compass).build())
        addPet()
    }

    private fun addPet() {
        val size = (145 * resources.displayMetrics.density).toInt()
        val lp = WindowManager.LayoutParams(
            size, size,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        ).apply { gravity = Gravity.TOP or Gravity.START; x = 100; y = 450 }
        val v = PetView(this, skin)
        v.onTap = { if (islandShowing) hideIsland() else showIsland() }
        v.layoutParams = lp
        pet = v
        wm.addView(v, lp)
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        if (switchSkin >= 0) {
            skin = switchSkin
            switchSkin = -1
            pet?.setSkin(skin)
        }
        return START_STICKY
    }

    private fun showIsland() {
        if (islandShowing) return
        islandShowing = true
        val ll = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(20, 10, 20, 10)
            background = GradientDrawable().apply {
                cornerRadius = 100f
                setColor(0xE61A1A2E.toInt())
            }
        }
        fun mkBtn(t: String, act: () -> Unit) = TextView(this).apply {
            text = t; textSize = 14f; setTextColor(0xFFFFFFFF.toInt())
            setPadding(18, 8, 18, 8)
            setOnClickListener { act() }
        }
        ll.addView(mkBtn("跳舞") { pet?.startDance(2500) })
        ll.addView(mkBtn("摸摸头") { pet?.startPet(2000) })
        ll.addView(mkBtn("换模样") {
            skin = (skin + 1) % 4
            pet?.setSkin(skin)
        })
        ll.addView(mkBtn("收起") { hideIsland() })
        ll.addView(mkBtn("关闭") { hideIsland(); stopSelf() })
        val lp = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE,
            PixelFormat.TRANSLUCENT
        ).apply { gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL; y = 64 }
        island = ll
        wm.addView(ll, lp)
    }

    private fun hideIsland() {
        islandShowing = false
        island?.let { runCatching { wm.removeView(it) } }
        island = null
    }

    override fun onDestroy() {
        running = false
        hideIsland()
        pet?.let { runCatching { wm.removeView(it) } }
        pet = null
        super.onDestroy()
    }

    override fun onBind(i: Intent?): IBinder? = null
}

package com.local.miniwin

import android.annotation.SuppressLint
import android.content.Context
import android.graphics.Bitmap
import android.graphics.BitmapFactory
import android.graphics.Canvas
import android.graphics.Paint
import android.graphics.Path
import android.graphics.RectF
import android.os.Handler
import android.os.Looper
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import kotlin.math.abs
import kotlin.math.min
import kotlin.math.sin

class PetView(context: Context, skin: Int) : View(context) {
    var onTap: (() -> Unit)? = null
    private var bmp: Bitmap? = null
    private val heartP = Paint(Paint.ANTI_ALIAS_FLAG).apply { color = 0xFFFF5C8A.toInt() }
    private val handler = Handler(Looper.getMainLooper())
    private var t = 0f
    private var danceUntil = 0L
    private var petUntil = 0L
    private var heartT = 0f

    init {
        setSkin(skin)
        handler.post(tick)
    }

    fun setSkin(s: Int) {
        val ids = intArrayOf(
            R.drawable.pet1,
            R.drawable.pet2,
            R.drawable.pet3,
            R.drawable.pet4
        )
        bmp = runCatching {
            BitmapFactory.decodeResource(resources, ids[s.coerceIn(0, 3)])
        }.getOrNull()
        invalidate()
    }

    fun startDance(ms: Int) { danceUntil = System.currentTimeMillis() + ms }
    fun startPet(ms: Int) { petUntil = System.currentTimeMillis() + ms }

    private val tick = object : Runnable {
        override fun run() {
            t += 0.07f
            if (System.currentTimeMillis() < petUntil) heartT += 0.06f else heartT = 0f
            invalidate()
            handler.postDelayed(this, 33)
        }
    }

    override fun onDetachedFromWindow() {
        handler.removeCallbacksAndMessages(null)
        super.onDetachedFromWindow()
    }

    override fun onDraw(canvas: Canvas) {
        val w = width.toFloat()
        val h = height.toFloat()
        val now = System.currentTimeMillis()
        val dancing = now < danceUntil
        val petted = now < petUntil
        val breathe = 1f + 0.03f * sin(t)
        val sway = if (dancing) sin(t * 2.2f) * w * 0.07f else 0f
        val jump = if (dancing) -abs(sin(t * 2.2f)) * h * 0.08f else 0f
        val scale = if (petted) breathe * 1.06f else breathe

        val b = bmp
        if (b != null) {
            val bw = b.width.toFloat()
            val bh = b.height.toFloat()
            val k = min(w / bw, h / bh) * 0.92f * scale
            val dw = bw * k
            val dh = bh * k
            val left = (w - dw) / 2f + sway
            val top = (h - dh) / 2f + jump
            canvas.save()
            canvas.rotate(if (dancing) sin(t * 3f) * 8f else 0f, w / 2f + sway, h / 2f)
            canvas.drawBitmap(b, null, RectF(left, top, left + dw, top + dh), null)
            canvas.restore()
        }

        if (petted && heartT > 0f) {
            val hy = h * 0.18f - (heartT * 18f) % 35f
            canvas.drawCircle(w / 2f - 12f, hy, 8f, heartP)
            canvas.drawCircle(w / 2f + 12f, hy, 8f, heartP)
            canvas.drawPath(Path().apply {
                moveTo(w / 2f - 20f, hy)
                lineTo(w / 2f, hy + 22f)
                lineTo(w / 2f + 20f, hy)
                close()
            }, heartP)
        }
    }

    private var downX = 0f
    private var downY = 0f
    private var startX = 0
    private var startY = 0
    private var dragging = false

    @SuppressLint("ClickableViewAccessibility")
    override fun onTouchEvent(event: MotionEvent): Boolean {
        val wm = context.getSystemService(Context.WINDOW_SERVICE) as WindowManager
        val lp = layoutParams as? WindowManager.LayoutParams ?: return true
        when (event.actionMasked) {
            MotionEvent.ACTION_DOWN -> {
                downX = event.rawX
                downY = event.rawY
                startX = lp.x
                startY = lp.y
                dragging = false
                return true
            }
            MotionEvent.ACTION_MOVE -> {
                val dx = (event.rawX - downX).toInt()
                val dy = (event.rawY - downY).toInt()
                if (abs(dx) > 12 || abs(dy) > 12) dragging = true
                if (dragging) {
                    lp.x = startX + dx
                    lp.y = startY + dy
                    runCatching { wm.updateViewLayout(this, lp) }
                }
                return true
            }
            MotionEvent.ACTION_UP -> {
                if (!dragging) onTap?.invoke()
                return true
            }
        }
        return super.onTouchEvent(event)
    }
}

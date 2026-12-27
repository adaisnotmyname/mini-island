package com.example.island

import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.app.Service
import android.content.Context
import android.content.Intent
import android.graphics.Color
import android.graphics.PixelFormat
import android.graphics.drawable.GradientDrawable
import android.os.Build
import android.os.Handler
import android.os.IBinder
import android.os.Looper
import android.util.TypedValue
import android.view.Gravity
import android.view.MotionEvent
import android.view.View
import android.view.WindowManager
import android.widget.LinearLayout
import android.widget.TextView
import kotlin.math.abs

class IslandOverlayService : Service() {

    companion object {
        const val ACTION_SHOW = "com.example.island.action.SHOW"
        const val ACTION_HIDE = "com.example.island.action.HIDE"
        private const val CHANNEL_ID = "mini_island_overlay"
        private const val NOTIF_ID = 1001
    }

    private var windowManager: WindowManager? = null
    private var islandView: LinearLayout? = null
    private var titleView: TextView? = null
    private var timeView: TextView? = null
    private var detailView: TextView? = null
    private var expanded = false
    private val handler = Handler(Looper.getMainLooper())
    private val tickRunnable = object : Runnable {
        override fun run() {
            updateClock()
            handler.postDelayed(this, 1000)
        }
    }

    override fun onBind(intent: Intent?): IBinder? = null

    override fun onCreate() {
        super.onCreate()
        windowManager = getSystemService(Context.WINDOW_SERVICE) as WindowManager
        createNotificationChannel()
    }

    override fun onStartCommand(intent: Intent?, flags: Int, startId: Int): Int {
        when (intent?.action) {
            ACTION_HIDE -> {
                removeOverlay()
                stopForeground(STOP_FOREGROUND_REMOVE)
                stopSelf()
                return START_NOT_STICKY
            }
            else -> {
                startForeground(NOTIF_ID, buildNotification())
                showOverlay()
            }
        }
        return START_STICKY
    }

    override fun onDestroy() {
        handler.removeCallbacks(tickRunnable)
        removeOverlay()
        super.onDestroy()
    }

    private fun showOverlay() {
        if (islandView != null) return

        val density = resources.displayMetrics.density
        val root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            gravity = Gravity.CENTER_HORIZONTAL
            val bg = GradientDrawable().apply {
                cornerRadius = 28f * density
                setColor(Color.parseColor("#EE1A1A1A"))
            }
            background = bg
            setPadding((16 * density).toInt(), (8 * density).toInt(), (16 * density).toInt(), (8 * density).toInt())
        }

        val topRow = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
        }

        titleView = TextView(this).apply {
            text = "● Mini Island"
            setTextColor(Color.parseColor("#7DD3A8"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f)
        }

        timeView = TextView(this).apply {
            text = "--:--"
            setTextColor(Color.WHITE)
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 14f)
            setPadding((18 * density).toInt(), 0, (18 * density).toInt(), 0)
        }

        val hintView = TextView(this).apply {
            text = "tap"
            setTextColor(Color.parseColor("#AAAAAA"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 10f)
        }

        topRow.addView(titleView)
        topRow.addView(timeView)
        topRow.addView(hintView)

        detailView = TextView(this).apply {
            text = "Panel cepat\n• Ini prototipe island Android\n• Tap untuk buka/tutup\n• Tekan 'Stop Island' di app untuk menutup"
            setTextColor(Color.parseColor("#DDDDDD"))
            setTextSize(TypedValue.COMPLEX_UNIT_SP, 12f)
            setPadding(0, (10 * density).toInt(), 0, (4 * density).toInt())
            visibility = View.GONE
        }

        root.addView(topRow)
        root.addView(detailView)

        val type = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            WindowManager.LayoutParams.TYPE_APPLICATION_OVERLAY
        } else {
            @Suppress("DEPRECATION")
            WindowManager.LayoutParams.TYPE_PHONE
        }

        val params = WindowManager.LayoutParams(
            WindowManager.LayoutParams.WRAP_CONTENT,
            WindowManager.LayoutParams.WRAP_CONTENT,
            type,
            WindowManager.LayoutParams.FLAG_NOT_FOCUSABLE or
                WindowManager.LayoutParams.FLAG_LAYOUT_IN_SCREEN or
                WindowManager.LayoutParams.FLAG_LAYOUT_NO_LIMITS,
            PixelFormat.TRANSLUCENT
        ).apply {
            gravity = Gravity.TOP or Gravity.CENTER_HORIZONTAL
            y = (18 * density).toInt()
        }

        root.setOnTouchListener(object : View.OnTouchListener {
            private var downX = 0f
            private var downY = 0f
            private var startX = 0
            private var startY = 0
            private var moved = false

            override fun onTouch(v: View, event: MotionEvent): Boolean {
                when (event.action) {
                    MotionEvent.ACTION_DOWN -> {
                        downX = event.rawX
                        downY = event.rawY
                        startX = params.x
                        startY = params.y
                        moved = false
                        return true
                    }
                    MotionEvent.ACTION_MOVE -> {
                        val dx = (event.rawX - downX).toInt()
                        val dy = (event.rawY - downY).toInt()
                        if (abs(dx) > 8 || abs(dy) > 8) moved = true
                        if (moved) {
                            // allow slight horizontal drag for feel; keep mostly top
                            params.x = startX + dx
                            params.y = (startY + dy).coerceAtLeast(0)
                            windowManager?.updateViewLayout(root, params)
                        }
                        return true
                    }
                    MotionEvent.ACTION_UP -> {
                        if (!moved) toggleExpanded()
                        return true
                    }
                }
                return false
            }
        })

        islandView = root
        windowManager?.addView(root, params)
        updateClock()
        handler.postDelayed(tickRunnable, 1000)
    }

    private fun toggleExpanded() {
        expanded = !expanded
        detailView?.visibility = if (expanded) View.VISIBLE else View.GONE
        // Keep it simple: also refresh text with current date.
        if (expanded) {
            val now = java.text.SimpleDateFormat("EEEE, dd MMM yyyy", java.util.Locale.getDefault())
                .format(java.util.Date())
            detailView?.text = "Panel cepat\n• $now\n• Tap island untuk buka/tutup\n• Seret untuk geser posisi\n• Tekan 'Stop Island' di app untuk menutup"
        }
    }

    private fun updateClock() {
        val now = java.text.SimpleDateFormat("HH:mm", java.util.Locale.getDefault()).format(java.util.Date())
        timeView?.text = now
    }

    private fun removeOverlay() {
        handler.removeCallbacks(tickRunnable)
        islandView?.let {
            try {
                windowManager?.removeView(it)
            } catch (_: Exception) {
            }
        }
        islandView = null
        detailView = null
        titleView = null
        timeView = null
    }

    private fun createNotificationChannel() {
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            val channel = NotificationChannel(
                CHANNEL_ID,
                "Mini Island Overlay",
                NotificationManager.IMPORTANCE_LOW
            ).apply {
                description = "Menjaga overlay Mini Island tetap aktif"
            }
            val nm = getSystemService(NotificationManager::class.java)
            nm.createNotificationChannel(channel)
        }
    }

    private fun buildNotification(): Notification {
        val openIntent = Intent(this, MainActivity::class.java)
        val pending = PendingIntent.getActivity(
            this,
            0,
            openIntent,
            PendingIntent.FLAG_UPDATE_CURRENT or
                (if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.M) PendingIntent.FLAG_IMMUTABLE else 0)
        )

        val builder = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.O) {
            Notification.Builder(this, CHANNEL_ID)
        } else {
            @Suppress("DEPRECATION")
            Notification.Builder(this)
        }
        return builder
            .setContentTitle("Mini Island aktif")
            .setContentText("Overlay island sedang ditampilkan di atas layar.")
            .setSmallIcon(android.R.drawable.ic_menu_info_details)
            .setContentIntent(pending)
            .setOngoing(true)
            .build()
    }
}

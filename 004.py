"""Reloggy 004: новый визуальный стиль виджета."""
import math, pathlib, urllib.request

ROOT = pathlib.Path("app/src/main")
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'

def w(path, text):
    p = ROOT / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("+", p)

# Шрифт Poppins (открытая лицензия OFL)
(ROOT / "res/font").mkdir(parents=True, exist_ok=True)
for style in ("Light", "Medium"):
    urllib.request.urlretrieve(
        f"https://raw.githubusercontent.com/google/fonts/main/ofl/poppins/Poppins-{style}.ttf",
        ROOT / f"res/font/poppins_{style.lower()}.ttf")

def colors(**c):
    return "<resources>" + "".join(f'<color name="{k}">{v}</color>' for k, v in c.items()) + "</resources>"

w("res/values/colors.xml", colors(bg="#F2EEF0FA", card="#FFFFFF", text="#1B1B1F", muted="#5F6368", accent="#5B5BD6"))
w("res/values-night/colors.xml", colors(bg="#F2131314", card="#232428", text="#E8E8EA", muted="#A8ABB0", accent="#C2B5FF"))

def rect(color, radius):
    return f'<shape {NS}><solid android:color="@color/{color}"/><corners android:radius="{radius}dp"/></shape>'

w("res/drawable/widget_bg.xml", rect("bg", 32))
w("res/drawable/card_bg.xml", rect("card", 22))

# Фигура "cookie" в духе Material 3 Expressive
points = []
for i in range(180):
    a = math.tau * i / 180
    r = 46 * (1 + 0.075 * math.cos(9 * a))
    points.append(f"{50 + r * math.cos(a):.2f},{50 + r * math.sin(a):.2f}")
w("res/drawable/plus_bg.xml", f'''
<vector {NS} xmlns:aapt="http://schemas.android.com/aapt"
    android:width="64dp" android:height="64dp" android:viewportWidth="100" android:viewportHeight="100">
    <path android:pathData="M{" L".join(points)}Z">
        <aapt:attr name="android:fillColor">
            <gradient android:startX="0" android:startY="100" android:endX="100" android:endY="0"
                android:startColor="#4285F4" android:centerColor="#9B72CB" android:endColor="#D96570"/>
        </aapt:attr>
    </path>
    <path android:pathData="M50,34V66M34,50H66" android:strokeColor="#FFFFFF"
        android:strokeWidth="6" android:strokeLineCap="round"/>
</vector>''')

def clock(f12, f24, color):
    return f'''<TextClock android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:format12Hour="{f12}" android:format24Hour="{f24}" android:includeFontPadding="false"
        android:fontFamily="@font/poppins_light" android:textSize="60sp" android:textColor="@color/{color}"/>'''

def row(i):
    return f'''<LinearLayout android:id="@+id/row{i}" android:layout_width="match_parent"
        android:layout_height="48dp" android:layout_marginTop="4dp" android:gravity="center_vertical"
        android:background="@drawable/card_bg" android:visibility="gone">
        <TextView android:id="@+id/check{i}" android:layout_width="48dp" android:layout_height="48dp"
            android:gravity="center" android:textSize="20sp" android:textColor="@color/accent"/>
        <TextView android:id="@+id/title{i}" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:maxLines="1" android:ellipsize="end"
            android:fontFamily="@font/poppins_medium" android:textSize="14sp" android:textColor="@color/text"/>
        <TextView android:id="@+id/due{i}" android:layout_width="wrap_content" android:layout_height="wrap_content"
            android:paddingHorizontal="12dp" android:textSize="12sp" android:textColor="@color/muted"/>
    </LinearLayout>'''

w("res/layout/widget.xml", f'''
<LinearLayout {NS} android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:padding="14dp" android:background="@drawable/widget_bg">
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
        android:gravity="center_vertical" android:paddingHorizontal="6dp">
        <LinearLayout android:id="@+id/clock" android:layout_width="0dp" android:layout_weight="1"
            android:layout_height="wrap_content" android:orientation="vertical">
            <LinearLayout android:layout_width="wrap_content" android:layout_height="wrap_content">
                {clock("h", "HH", "text")}
                {clock(":mm", ":mm", "accent")}
            </LinearLayout>
            <TextClock android:layout_width="wrap_content" android:layout_height="wrap_content"
                android:format12Hour="EEEE, d MMMM" android:format24Hour="EEEE, d MMMM"
                android:fontFamily="@font/poppins_medium" android:textSize="13sp" android:textColor="@color/muted"/>
        </LinearLayout>
        <ImageView android:id="@+id/add" android:layout_width="64dp" android:layout_height="64dp"
            android:src="@drawable/plus_bg" android:contentDescription="Новая задача"/>
    </LinearLayout>
    <TextView android:id="@+id/empty" android:layout_width="match_parent" android:layout_height="wrap_content"
        android:padding="10dp" android:textSize="14sp" android:textColor="@color/muted"/>
    {"".join(row(i) for i in range(6))}
</LinearLayout>''')

rows = ",\n".join(f"            intArrayOf(R.id.row{i}, R.id.check{i}, R.id.title{i}, R.id.due{i})" for i in range(6))
w("java/com/reloggy/ClockWidget.kt", r'''
package com.reloggy

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.provider.AlarmClock
import android.view.View
import android.widget.RemoteViews

class ClockWidget : AppWidgetProvider() {
    override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) {
        refresh(context)
        SyncWorker.schedule(context)
    }

    override fun onAppWidgetOptionsChanged(c: Context, m: AppWidgetManager, id: Int, o: Bundle) = refresh(c)

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == "done") {
            SyncWorker.complete(context, intent.data!!.lastPathSegment!!)
            refresh(context)
        } else super.onReceive(context, intent)
    }

    companion object {
        private val rows = listOf(
ROWS
        )
        private const val FLAGS = PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE

        fun refresh(c: Context) {
            val manager = AppWidgetManager.getInstance(c)
            manager.getAppWidgetIds(ComponentName(c, ClockWidget::class.java)).forEach { id ->
                val height = manager.getAppWidgetOptions(id)
                    .getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 250)
                manager.updateAppWidget(id, views(c, ((height - 140) / 52).coerceIn(0, 6)))
            }
        }

        private fun views(c: Context, count: Int): RemoteViews {
            val prefs = c.getSharedPreferences("reloggy", Context.MODE_PRIVATE)
            val cache = prefs.getString("tasks", null)
            val pending = prefs.getStringSet("done", emptySet())!!
            val tasks = cache.orEmpty().lines().map { it.split('\t') }.filter { it.size == 3 }
            val v = RemoteViews(c.packageName, R.layout.widget)

            fun open(code: Int, intent: Intent) = PendingIntent.getActivity(
                c, code, intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK), FLAGS
            )
            val app = Intent(c, MainActivity::class.java)
            v.setOnClickPendingIntent(R.id.add, open(2, Intent(app).putExtra("add", true)))
            v.setOnClickPendingIntent(R.id.clock, open(3, Intent(AlarmClock.ACTION_SHOW_ALARMS)))
            v.setOnClickPendingIntent(R.id.empty, open(1, app))
            v.setTextViewText(R.id.empty, if (cache == null) "Нажми, чтобы подключить Google Tasks" else "Всё сделано ✨")
            v.setViewVisibility(R.id.empty, if (tasks.isEmpty() && count > 0) View.VISIBLE else View.GONE)

            rows.forEachIndexed { i, (row, check, title, due) ->
                val task = tasks.getOrNull(i).takeIf { i < count }
                v.setViewVisibility(row, if (task == null) View.GONE else View.VISIBLE)
                if (task == null) return@forEachIndexed
                val (id, name, date) = task
                val waiting = id in pending
                v.setTextViewText(check, if (waiting) "●" else "○")
                v.setTextViewText(title, name)
                v.setTextViewText(due, if (waiting) "отправляется" else date)
                val done = Intent(c, ClockWidget::class.java).setAction("done")
                    .setData(Uri.parse("reloggy://done/$id"))
                v.setOnClickPendingIntent(check, PendingIntent.getBroadcast(c, 0, done, FLAGS))
                v.setOnClickPendingIntent(title, open(1, app))
            }
            return v
        }
    }
}
'''.replace("ROWS", rows))

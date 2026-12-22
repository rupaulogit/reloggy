"""Reloggy 002: виджет."""
import pathlib

def w(path, text):
    p = pathlib.Path("app/src/main") / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("+", p)

NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'

def colors(bg, text, muted):
    return f'''<resources>
    <color name="bg">{bg}</color>
    <color name="text">{text}</color>
    <color name="muted">{muted}</color>
</resources>'''

w("res/values/colors.xml", colors("#F5F0F4F9", "#1F1F1F", "#575B5F"))
w("res/values-night/colors.xml", colors("#F21E1F20", "#E3E3E3", "#A8ABB0"))

w("res/drawable/widget_bg.xml", f'''
<shape {NS}>
    <solid android:color="@color/bg" />
    <corners android:radius="28dp" />
</shape>''')

GRADIENT = '<gradient android:angle="45" android:startColor="#4285F4" android:centerColor="#9B72CB" android:endColor="#D96570" />'
w("res/drawable/plus_bg.xml", f'<shape {NS} android:shape="oval">{GRADIENT}</shape>')
w("res/drawable/ic_launcher.xml", f'<shape {NS} android:shape="oval">{GRADIENT}<size android:width="108dp" android:height="108dp" /></shape>')

w("res/layout/widget.xml", f'''
<LinearLayout {NS}
    android:layout_width="match_parent" android:layout_height="match_parent"
    android:orientation="vertical" android:padding="20dp"
    android:background="@drawable/widget_bg">
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
        android:gravity="center_vertical">
        <LinearLayout android:id="@+id/clock" android:layout_width="0dp"
            android:layout_height="wrap_content" android:layout_weight="1"
            android:orientation="vertical">
            <TextClock android:layout_width="wrap_content" android:layout_height="wrap_content"
                android:format12Hour="h:mm" android:format24Hour="HH:mm"
                android:fontFamily="sans-serif-light" android:includeFontPadding="false"
                android:textSize="56sp" android:textColor="@color/text" />
            <TextClock android:layout_width="wrap_content" android:layout_height="wrap_content"
                android:format12Hour="EEEE, d MMMM" android:format24Hour="EEEE, d MMMM"
                android:textSize="15sp" android:textColor="@color/muted" />
        </LinearLayout>
        <TextView android:id="@+id/add" android:layout_width="52dp" android:layout_height="52dp"
            android:background="@drawable/plus_bg" android:gravity="center"
            android:contentDescription="Новая задача"
            android:text="+" android:textSize="28sp" android:textColor="#FFFFFF" />
    </LinearLayout>
    <TextView android:id="@+id/tasks" android:layout_width="match_parent"
        android:layout_height="0dp" android:layout_weight="1" android:layout_marginTop="14dp"
        android:lineSpacingExtra="8dp" android:ellipsize="end" android:maxLines="8"
        android:textSize="15sp" android:textColor="@color/text" />
</LinearLayout>''')

w("res/xml/clock_widget_info.xml", f'''
<appwidget-provider {NS}
    android:initialLayout="@layout/widget"
    android:minWidth="250dp" android:minHeight="110dp"
    android:targetCellWidth="4" android:targetCellHeight="3"
    android:resizeMode="horizontal|vertical"
    android:updatePeriodMillis="1800000" />''')

w("java/com/reloggy/ClockWidget.kt", r'''
package com.reloggy

import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.provider.AlarmClock
import android.widget.RemoteViews

class ClockWidget : AppWidgetProvider() {
    override fun onUpdate(context: Context, manager: AppWidgetManager, ids: IntArray) =
        ids.forEach { manager.updateAppWidget(it, views(context)) }

    companion object {
        fun refresh(context: Context) {
            val manager = AppWidgetManager.getInstance(context)
            val name = ComponentName(context, ClockWidget::class.java)
            manager.getAppWidgetIds(name).forEach { manager.updateAppWidget(it, views(context)) }
        }

        private fun views(c: Context): RemoteViews {
            val cache = c.getSharedPreferences("reloggy", Context.MODE_PRIVATE)
                .getString("tasks", null)
            val text = when {
                cache == null -> "Нажми, чтобы подключить Google Tasks"
                cache.isEmpty() -> "Всё сделано"
                else -> cache
            }
            fun activity(code: Int, intent: Intent) = PendingIntent.getActivity(
                c, code, intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK),
                PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
            )
            val app = Intent(c, MainActivity::class.java)
            return RemoteViews(c.packageName, R.layout.widget).apply {
                setTextViewText(R.id.tasks, text)
                setOnClickPendingIntent(R.id.tasks, activity(1, app))
                setOnClickPendingIntent(R.id.add, activity(2, Intent(app).putExtra("add", true)))
                setOnClickPendingIntent(R.id.clock, activity(3, Intent(AlarmClock.ACTION_SHOW_ALARMS)))
            }
        }
    }
}
''')

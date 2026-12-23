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
        WeatherWorker.schedule(context)
    }

    override fun onAppWidgetOptionsChanged(c: Context, m: AppWidgetManager, id: Int, o: Bundle) = refresh(c)

    override fun onReceive(context: Context, intent: Intent) {
        if (intent.action == "date") refresh(context)
        else if (intent.action == "done") {
            SyncWorker.complete(context, intent.data!!.lastPathSegment!!)
            refresh(context)
        } else super.onReceive(context, intent)
    }

    companion object {
        private val rows = listOf(
            intArrayOf(R.id.row0, R.id.check0, R.id.title0, R.id.due0),
            intArrayOf(R.id.row1, R.id.check1, R.id.title1, R.id.due1),
            intArrayOf(R.id.row2, R.id.check2, R.id.title2, R.id.due2),
            intArrayOf(R.id.row3, R.id.check3, R.id.title3, R.id.due3),
            intArrayOf(R.id.row4, R.id.check4, R.id.title4, R.id.due4),
            intArrayOf(R.id.row5, R.id.check5, R.id.title5, R.id.due5)
        )
        private const val FLAGS = PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE

        fun refresh(c: Context) {
            val manager = AppWidgetManager.getInstance(c)
            L.load(c)
            val midnight = java.time.LocalDate.now().plusDays(1)
                .atStartOfDay(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli()
            c.getSystemService(android.app.AlarmManager::class.java).set(
                android.app.AlarmManager.RTC, midnight + 1000,
                PendingIntent.getBroadcast(c, 9, Intent(c, ClockWidget::class.java).setAction("date"), FLAGS))
            manager.getAppWidgetIds(ComponentName(c, ClockWidget::class.java)).forEach { id ->
                val height = manager.getAppWidgetOptions(id)
                    .getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 250)
                manager.updateAppWidget(id, views(c, Look.count(c, height)))
            }
        }

        private fun views(c: Context, count: Int): RemoteViews {
            val prefs = c.getSharedPreferences("reloggy", Context.MODE_PRIVATE)
            val cache = prefs.getString("tasks", null)
            val pending = prefs.getStringSet("done", emptySet())!!
            val tasks = cache.orEmpty().lines().map { it.split('\t') }.filter { it.size == 3 }
            val v = Look.views(c)

            fun open(code: Int, intent: Intent) = PendingIntent.getActivity(
                c, code, intent.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK or Intent.FLAG_ACTIVITY_CLEAR_TASK), FLAGS
            )
            val app = Intent(c, MainActivity::class.java)
            v.setOnClickPendingIntent(R.id.add, open(2, Intent(app).putExtra("add", true)))
            v.setOnClickPendingIntent(R.id.clock, open(3, Intent(AlarmClock.ACTION_SHOW_ALARMS)))
            v.setOnClickPendingIntent(R.id.empty, open(1, app))
            v.setOnClickPendingIntent(R.id.root, open(1, app))
            v.setTextViewText(R.id.empty, if (cache == null) L.t("connect") else L.t("done"))
            v.setViewVisibility(R.id.empty, if (tasks.isEmpty() && count > 0) View.VISIBLE else View.GONE)

            rows.forEachIndexed { i, (row, check, title, due) ->
                val task = tasks.getOrNull(i).takeIf { i < count }
                v.setViewVisibility(row, if (task == null) View.GONE else View.VISIBLE)
                if (task == null) return@forEachIndexed
                val (id, name, date) = task
                val waiting = id in pending
                v.setTextViewText(check, if (waiting) "●" else "○")
                v.setTextViewText(title, name)
                v.setTextViewText(due, if (waiting) L.t("sending") else date)
                val done = Intent(c, ClockWidget::class.java).setAction("done")
                    .setData(Uri.parse("reloggy://done/$id"))
                v.setOnClickPendingIntent(check, PendingIntent.getBroadcast(c, 0, done, FLAGS))
                v.setOnClickPendingIntent(title, open(1, app))
            }
            return v
        }
    }
}

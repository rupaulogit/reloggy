package com.reloggy

import android.content.Context
import android.widget.RemoteViews
import kotlin.math.roundToInt

object Look {
    fun prefs(c: Context) = c.getSharedPreferences("look", Context.MODE_PRIVATE)
    fun style(c: Context): String {
        val p = prefs(c)
        val style = p.getString("style", "flip")!!
        if (style != "side" && style != "stack" && !p.contains("layout")) return style
        val right = style == "side" || style == "stack" || p.getString("layout", "") == "side"
        val new = if (style == "side" || style == "stack") "classic" else style
        val edit = p.edit().remove("layout").putString("style", new)
        if (right) edit.putString("pos", "right")
        edit.apply()
        return new
    }
    private fun flip(c: Context) = side(c) || style(c) != "classic"
    fun header(c: Context) = if (style(c) == "htc") 190 else if (flip(c)) 170 else 140

    private fun side(c: Context): Boolean {
        style(c)
        return prefs(c).getString("pos", "below") == "right"
    }
    fun count(c: Context, height: Int) =
        if (side(c)) 3 else ((height - header(c)) / 52).coerceIn(0, 6)

    fun views(c: Context): RemoteViews {
        val bg = prefs(c).getString("bg", "clear")
        val right = side(c)
        val (light, dark) = when (style(c)) {
            "htc" -> if (right) R.layout.w_side_htc_light to R.layout.w_side_htc_dark else R.layout.w_htc_light to R.layout.w_htc_dark
            "pill" -> if (right) R.layout.w_side_pill_light to R.layout.w_side_pill_dark else R.layout.w_pill_light to R.layout.w_pill_dark
            "bubble" -> if (right) R.layout.w_side_bubble_light to R.layout.w_side_bubble_dark else R.layout.w_bubble_light to R.layout.w_bubble_dark
            "classic" -> if (right) R.layout.w_side_light to R.layout.w_side_dark else R.layout.w_classic_light to R.layout.w_classic_dark
            else -> if (right) R.layout.w_side_flip_light to R.layout.w_side_flip_dark else R.layout.w_flip_light to R.layout.w_flip_dark
        }
        val layout = if (bg == "white") dark else light
        val v = RemoteViews(c.packageName, layout)
        v.setInt(R.id.root, "setBackgroundResource", when (bg) {
            "white" -> R.drawable.bg_white
            "black" -> R.drawable.bg_black
            else -> 0
        })
        if (flip(c)) {
            val w = prefs(c).getString("wx", null)?.split('\t')
            v.setTextViewText(R.id.city, w?.get(0) ?: L.t("setcity"))
            if (w != null) {
                val code = w[1].toInt()
                v.setImageViewResource(R.id.wx, when (code) {
                    0 -> R.drawable.wx_sun
                    1, 2 -> R.drawable.wx_partly
                    3, 45, 48 -> R.drawable.wx_cloud
                    in 71..77, 85, 86 -> R.drawable.wx_snow
                    in 95..99 -> R.drawable.wx_storm
                    else -> R.drawable.wx_rain
                })
                fun deg(s: String) = "${s.toDouble().roundToInt()}°"
                v.setTextViewText(R.id.temp, deg(w[2]))
                v.setTextViewText(R.id.range, "↑${deg(w[3])}  ↓${deg(w[4])}")
            }
        }
        val time = if (android.text.format.DateFormat.is24HourFormat(c)) "" else "a · "
        v.setTextViewText(R.id.date, java.time.LocalDateTime.now()
            .format(java.time.format.DateTimeFormatter.ofPattern(time + "EEE, d MMM", L.locale)))
        return v
    }
}

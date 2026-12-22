package com.reloggy

import android.content.Context
import android.widget.RemoteViews
import kotlin.math.roundToInt

object Look {
    fun prefs(c: Context) = c.getSharedPreferences("look", Context.MODE_PRIVATE)
    private fun style(c: Context) = prefs(c).getString("style", "flip")!!
    private fun flip(c: Context) = style(c) != "classic"
    fun header(c: Context) = if (flip(c)) 170 else 140

    fun views(c: Context): RemoteViews {
        val bg = prefs(c).getString("bg", "clear")
        val (light, dark) = when (style(c)) {
            "classic" -> R.layout.w_classic_light to R.layout.w_classic_dark
            "pill" -> R.layout.w_pill_light to R.layout.w_pill_dark
            "bubble" -> R.layout.w_bubble_light to R.layout.w_bubble_dark
            "stack" -> R.layout.w_stack_light to R.layout.w_stack_dark
            else -> R.layout.w_flip_light to R.layout.w_flip_dark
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
            v.setTextViewText(R.id.city, w?.get(0) ?: "Укажи город в приложении")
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
        return v
    }
}

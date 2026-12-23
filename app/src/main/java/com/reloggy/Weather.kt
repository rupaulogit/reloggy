package com.reloggy

import android.content.Context
import androidx.work.*
import java.net.URL
import java.net.URLEncoder
import java.util.concurrent.TimeUnit
import org.json.JSONObject

class WeatherWorker(c: Context, p: WorkerParameters) : Worker(c, p) {
    override fun doWork(): Result = try {
        load(applicationContext)
        Result.success()
    } catch (e: Exception) {
        Result.retry()
    }

    private fun get(url: String) = JSONObject(URL(url).readText())

    private fun load(c: Context) {
        val city = Look.prefs(c).getString("city", "")!!
        if (city.isBlank()) return
        val saved = Look.prefs(c).getString("place", null)?.split('\t')
        val place = if (saved != null) JSONObject().put("name", saved[0])
            .put("latitude", saved[1].toDouble()).put("longitude", saved[2].toDouble())
        else get("https://geocoding-api.open-meteo.com/v1/search?count=1&language=${L.lang}&name=" +
            URLEncoder.encode(city, "UTF-8")).getJSONArray("results").getJSONObject(0)
        val f = get("https://api.open-meteo.com/v1/forecast?latitude=${place.getDouble("latitude")}" +
            "&longitude=${place.getDouble("longitude")}&current=temperature_2m,weather_code" +
            "&daily=temperature_2m_max,temperature_2m_min&timezone=auto&forecast_days=1")
        val now = f.getJSONObject("current")
        val day = f.getJSONObject("daily")
        Look.prefs(c).edit().putString("wx", listOf(
            place.getString("name"), now.getInt("weather_code"), now.getDouble("temperature_2m"),
            day.getJSONArray("temperature_2m_max").getDouble(0),
            day.getJSONArray("temperature_2m_min").getDouble(0)
        ).joinToString("\t")).apply()
        ClockWidget.refresh(c)
    }

    companion object {
        private val online = Constraints.Builder().setRequiredNetworkType(NetworkType.CONNECTED).build()

        fun now(c: Context) {
            WorkManager.getInstance(c).enqueueUniqueWork("wx-now", ExistingWorkPolicy.REPLACE,
                OneTimeWorkRequestBuilder<WeatherWorker>().setConstraints(online).build())
        }

        fun schedule(c: Context) {
            WorkManager.getInstance(c).enqueueUniquePeriodicWork("wx", ExistingPeriodicWorkPolicy.KEEP,
                PeriodicWorkRequestBuilder<WeatherWorker>(60, TimeUnit.MINUTES).setConstraints(online).build())
        }
    }
}

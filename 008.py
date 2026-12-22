"""Reloggy 008: flip-часы, погода, фон виджета, иконка, релизы."""
import pathlib, re

M = pathlib.Path("app/src/main")
K = M / "java/com/reloggy"
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'

def w(p, text):
    p = pathlib.Path(p)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("+", p)

def patch(p, old, new):
    p = pathlib.Path(p)
    t = p.read_text(encoding="utf-8")
    if new not in t:
        assert old in t, f"Не найдено в {p}: {old}"
        p.write_text(t.replace(old, new, 1), encoding="utf-8")

def vector(paths, size=100):
    body = "".join(
        f'<path android:pathData="{d}" android:fillColor="{f}" android:strokeColor="{s}" android:strokeWidth="{sw}" android:strokeLineCap="round"/>'
        for d, f, s, sw in paths)
    return f'<vector {NS} android:width="{size}dp" android:height="{size}dp" android:viewportWidth="{size}" android:viewportHeight="{size}">{body}</vector>'

NONE = "#00000000"
def fill(d, c): return (d, c, NONE, 0)
def line(d, c, sw=5): return (d, NONE, c, sw)

# Фирменные значки погоды
sun = fill("M62,14a20,20 0 1,1 -0.1,0z", "#FFB938")
cloud = fill("M26,76C4,76 6,46 29,48C31,24 66,22 70,47C94,43 98,76 74,76Z", "#E9ECFF")
drops = [line(f"M{x},82l-5,11", "#5B8CFF") for x in (38, 56, 74)]
icons = {
    "sun": [fill("M50,22a28,28 0 1,1 -0.1,0z", "#FFB938")],
    "partly": [sun, cloud], "cloud": [cloud], "rain": [cloud, *drops],
    "snow": [cloud, *[line(f"M{x},86h0.1", "#A8C7FA", 8) for x in (36, 54, 72)]],
    "storm": [cloud, fill("M52,66L40,86h10l-4,14l18,-22h-11l6,-12z", "#D96570")],
}
for name, paths in icons.items():
    w(M / f"res/drawable/wx_{name}.xml", vector(paths))

# Адаптивная иконка: две flip-карточки 10:10 и солнце
card = lambda x: fill(f"M{x+4},38h18q4,0 4,4v26q0,4 -4,4h-18q-4,0 -4,-4v-26q0,-4 4,-4z", "#FFFFFF")
digits = [line(f"M{x+5},49l4,-3v18", "#1B1B1F", 3) for x in (26, 56)] + \
         [line(f"M{x+15},50q0,-4 3,-4q3,0 3,4v10q0,4 -3,4q-3,0 -3,-4z", "#1B1B1F", 3) for x in (26, 56)]
art = [card(26), card(56), *digits, line("M26,55h26M56,55h26", "#559B72CB", 1),
       fill("M70,24a9,9 0 1,1 -0.1,0z", "#FFB938")]
w(M / "res/drawable/ic_fg.xml", vector(art, 108))
w(M / "res/drawable/ic_mono.xml", vector(digits, 108).replace("#1B1B1F", "#FFFFFF"))
w(M / "res/drawable/ic_bg.xml", f'<shape {NS}><gradient android:angle="45" android:startColor="#4285F4" android:centerColor="#9B72CB" android:endColor="#D96570"/></shape>')
w(M / "res/mipmap-anydpi-v26/ic_launcher.xml", f'''<adaptive-icon {NS}>
    <background android:drawable="@drawable/ic_bg"/><foreground android:drawable="@drawable/ic_fg"/>
    <monochrome android:drawable="@drawable/ic_mono"/></adaptive-icon>''')
patch(M / "AndroidManifest.xml", "@drawable/ic_launcher", "@mipmap/ic_launcher")

# Макеты: два стиля x светлый и тёмный текст
w(M / "res/drawable/flip_bg.xml", f'<shape {NS}><gradient android:angle="270" android:startColor="#FFFFFF" android:endColor="#E4E6F2"/><corners android:radius="22dp"/></shape>')

def flip(i, f12, f24):
    return f'''<FrameLayout android:layout_width="0dp" android:layout_weight="1" android:layout_height="120dp"
        android:layout_margin="4dp" android:background="@drawable/flip_bg">
        <TextClock android:layout_width="match_parent" android:layout_height="match_parent" android:gravity="center"
            android:format12Hour="{f12}" android:format24Hour="{f24}" android:textSize="84dp"
            android:fontFamily="@font/poppins_medium" android:textColor="#1B1B1F"/>
        <ImageView android:layout_width="match_parent" android:layout_height="1dp"
            android:layout_gravity="center_vertical" android:src="#669096A8" android:scaleType="fitXY"/>
    </FrameLayout>'''

def label(i, size, extra=""):
    return f'<TextView android:id="@+id/{i}" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textSize="{size}sp" android:textColor="@color/text" {extra}/>'

header = f'''<FrameLayout android:layout_width="match_parent" android:layout_height="wrap_content">
    <LinearLayout android:id="@+id/clock" android:layout_width="match_parent" android:layout_height="wrap_content">
        {flip(0, "h", "HH")}{flip(1, "mm", "mm")}</LinearLayout>
    <ImageView android:id="@+id/wx" android:layout_width="68dp" android:layout_height="68dp"
        android:layout_gravity="bottom|center_horizontal"/>
</FrameLayout>
<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:gravity="center_vertical" android:paddingHorizontal="6dp">
    <LinearLayout android:layout_width="0dp" android:layout_weight="1" android:layout_height="wrap_content" android:orientation="vertical">
        {label("city", 15, 'android:maxLines="1"')}
        <TextClock android:layout_width="wrap_content" android:layout_height="wrap_content" android:textSize="13sp"
            android:format12Hour="a · EEE, d MMM" android:format24Hour="EEE, d MMM" android:textColor="@color/muted"/>
    </LinearLayout>
    {label("temp", 34, 'android:fontFamily="@font/poppins_medium"')}
    {label("range", 12, 'android:paddingHorizontal="8dp"')}
    <ImageView android:id="@+id/add" android:layout_width="48dp" android:layout_height="48dp"
        android:src="@drawable/plus_bg" android:contentDescription="+"/>
</LinearLayout>
'''

base = (M / "res/layout/widget.xml").read_text(encoding="utf-8")
if "@+id/root" not in base:
    base = base.replace('android:orientation="vertical" android:padding="14dp"',
                        'android:id="@+id/root" android:orientation="vertical" android:padding="14dp"', 1)
start = base.index('<LinearLayout android:layout_width="match_parent"')
styles = {"classic": base, "flip": base[:start] + header + base[base.index('<TextView android:id="@+id/empty"'):]}
for name, xml in styles.items():
    cut = xml.index('<LinearLayout android:id="@+id/row0"')
    top, rest = xml[:cut], xml[cut:]
    for tone, main, muted in (("light", "#FFFFFF", "#E6FFFFFF"), ("dark", "#1B1B1F", "#55585E")):
        shadow = ' android:shadowColor="#99000000" android:shadowRadius="6"' if tone == "light" else ""
        t = top.replace('android:textColor="@color/text"', f'android:textColor="{main}"{shadow}')
        t = t.replace('android:textColor="@color/muted"', f'android:textColor="{muted}"{shadow}')
        t = t.replace("@color/accent", "#C2B5FF" if tone == "light" else "#5B5BD6")
        w(M / f"res/layout/w_{name}_{tone}.xml", t + rest)

w(K / "Look.kt", r'''
package com.reloggy

import android.content.Context
import android.widget.RemoteViews
import kotlin.math.roundToInt

object Look {
    fun prefs(c: Context) = c.getSharedPreferences("look", Context.MODE_PRIVATE)
    private fun flip(c: Context) = prefs(c).getString("style", "flip") == "flip"
    fun header(c: Context) = if (flip(c)) 240 else 140

    fun views(c: Context): RemoteViews {
        val bg = prefs(c).getString("bg", "clear")
        val layout = if (flip(c)) {
            if (bg == "white") R.layout.w_flip_dark else R.layout.w_flip_light
        } else {
            if (bg == "white") R.layout.w_classic_dark else R.layout.w_classic_light
        }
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
                v.setTextViewText(R.id.range, "↑${deg(w[3])}\n↓${deg(w[4])}")
            }
        }
        return v
    }
}
''')
for name, color in (("white", "#F5FFFFFF"), ("black", "#F2000000")):
    w(M / f"res/drawable/bg_{name}.xml", f'<shape {NS}><solid android:color="{color}"/><corners android:radius="28dp"/></shape>')

w(K / "Weather.kt", r'''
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
        val place = get("https://geocoding-api.open-meteo.com/v1/search?count=1&language=ru&name=" +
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
''')

w(K / "Settings.kt", r'''
package com.reloggy

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun WidgetSettings() {
    val c = LocalContext.current
    val prefs = Look.prefs(c)
    var open by remember { mutableStateOf(false) }
    var bg by remember { mutableStateOf(prefs.getString("bg", "clear")!!) }
    var style by remember { mutableStateOf(prefs.getString("style", "flip")!!) }
    var city by remember { mutableStateOf(prefs.getString("city", "")!!) }

    fun save(key: String, value: String) {
        prefs.edit().putString(key, value).apply()
        ClockWidget.refresh(c)
    }

    @Composable
    fun Choice(options: List<Pair<String, String>>, value: String, pick: (String) -> Unit) {
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            options.forEach { (id, name) ->
                FilterChip(selected = value == id, onClick = { pick(id) }, label = { Text(name) })
            }
        }
    }

    FilledTonalButton(onClick = { open = true }) { Text("Настроить виджет") }
    if (open) ModalBottomSheet(onDismissRequest = { open = false }) {
        Column(Modifier.padding(24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Часы", style = MaterialTheme.typography.titleMedium)
            Choice(listOf("flip" to "Flip", "classic" to "Классика"), style) { style = it; save("style", it) }
            Text("Фон", style = MaterialTheme.typography.titleMedium)
            Choice(listOf("clear" to "Прозрачный", "white" to "Белый", "black" to "Чёрный"), bg) { bg = it; save("bg", it) }
            OutlinedTextField(city, { city = it }, label = { Text("Город для погоды") }, singleLine = true)
            Button(onClick = {
                prefs.edit().remove("wx").apply()
                save("city", city.trim())
                WeatherWorker.now(c)
                open = false
            }) { Text("Сохранить город") }
            Text("Погода: Open-Meteo.com (CC BY 4.0)", style = MaterialTheme.typography.bodySmall)
        }
    }
}
''')

cw = K / "ClockWidget.kt"
patch(cw, "val v = RemoteViews(c.packageName, R.layout.widget)", "val v = Look.views(c)")
patch(cw, "((height - 140) / 52)", "((height - Look.header(c)) / 52)")
patch(cw, "SyncWorker.schedule(context)", "SyncWorker.schedule(context)\n        WeatherWorker.schedule(context)")
patch(K / "MainActivity.kt", "            AccountRow(", "            WidgetSettings()\n            AccountRow(")

# Версии и релизы
g = "app/build.gradle.kts"
patch(g, "versionCode = 1\n", 'versionCode = (System.getenv("VERSION_CODE") ?: "1").toInt()\n')
patch(g, 'versionName = "0.1"', 'versionName = System.getenv("VERSION_NAME") ?: "0.4-dev"')
patch(g, "    buildFeatures", '    buildTypes {\n        getByName("release") { signingConfig = signingConfigs.getByName("debug") }\n    }\n    buildFeatures')

w(".github/workflows/build.yml", r'''
name: Release APK
on: workflow_dispatch
permissions:
  contents: write
jobs:
  release:
    runs-on: ubuntu-latest
    env:
      VERSION_CODE: ${{ github.run_number }}
      VERSION_NAME: 0.4.${{ github.run_number }}
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 17 }
      - uses: gradle/actions/setup-gradle@v4
        with: { gradle-version: '8.9' }
      - run: gradle testDebugUnitTest assembleDebug assembleRelease
      - name: Tag and release
        env:
          GH_TOKEN: ${{ github.token }}
        run: |
          cp app/build/outputs/apk/debug/app-debug.apk reloggy-$VERSION_NAME-debug.apk
          cp app/build/outputs/apk/release/app-release.apk reloggy-$VERSION_NAME.apk
          gh release create v$VERSION_NAME reloggy-*.apk --target $GITHUB_SHA --title "Reloggy $VERSION_NAME" --generate-notes
''')

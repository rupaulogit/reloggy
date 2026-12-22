"""Reloggy 009: компактный виджет, выбор города, новые стили часов."""
import pathlib

M = pathlib.Path("app/src/main")
K = M / "java/com/reloggy"
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'
WRAP = 'android:layout_width="wrap_content" android:layout_height="wrap_content"'

def w(p, text):
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("+", p)

def shape(name, inner, kind="rectangle"):
    w(M / f"res/drawable/{name}.xml", f'<shape {NS} android:shape="{kind}">{inner}</shape>')

GRAD = '<gradient android:angle="45" android:startColor="#4285F4" android:centerColor="#9B72CB" android:endColor="#D96570"/>'
shape("pill_bg", GRAD + '<corners android:radius="44dp"/>')
shape("dot_grad", GRAD, "oval")
shape("dot_white", '<solid android:color="#F7F7FC"/>', "oval")

def time(f12, f24, size, color, extra=""):
    return (f'<TextClock {WRAP} android:format12Hour="{f12}" android:format24Hour="{f24}" '
            f'android:textSize="{size}dp" android:textColor="{color}" android:includeFontPadding="false" '
            f'android:fontFamily="@font/poppins_medium" {extra}/>')

def box(width, height, bg, child, hinge=False):
    line = ('<ImageView android:layout_width="match_parent" android:layout_height="1dp" '
            'android:layout_gravity="center_vertical" android:src="#669096A8" android:scaleType="fitXY"/>') if hinge else ""
    return (f'<FrameLayout android:layout_width="{width}dp" android:layout_height="{height}dp" '
            f'android:layout_marginEnd="6dp" android:background="@drawable/{bg}">{child}{line}</FrameLayout>')

CENTER = 'android:layout_gravity="center"'
def digit(f12, f24, color="#1B1B1F", size=50):
    return time(f12, f24, size, color, CENTER)

styles = {
    "flip": box(70, 88, "flip_bg", digit("h", "HH"), True) + box(70, 88, "flip_bg", digit("mm", "mm"), True),
    "pill": box(150, 80, "pill_bg", digit("h:mm", "HH:mm", "#FFFFFF", 44)),
    "bubble": box(76, 76, "dot_white", digit("h", "HH", size=38)) + box(76, 76, "dot_grad", digit("mm", "mm", "#FFFFFF", 38)),
    "stack": f'<LinearLayout {WRAP} android:orientation="vertical">'
             + time("h", "HH", 52, "@color/text") + time("mm", "mm", 52, "@color/accent") + '</LinearLayout>',
}

def text(i, size, extra=""):
    return f'<TextView android:id="@+id/{i}" {WRAP} android:textSize="{size}sp" android:textColor="@color/text" android:maxLines="1" {extra}/>'

def header(left):
    return f'''<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center_vertical">
    <LinearLayout android:id="@+id/clock" {WRAP}>{left}</LinearLayout>
    <LinearLayout android:layout_width="0dp" android:layout_weight="1" android:layout_height="wrap_content"
        android:orientation="vertical" android:gravity="end">
        <LinearLayout {WRAP} android:gravity="center_vertical">
            <ImageView android:id="@+id/wx" android:layout_width="36dp" android:layout_height="36dp"/>
            {text("temp", 24, 'android:fontFamily="@font/poppins_medium" android:paddingStart="4dp"')}
        </LinearLayout>
        {text("range", 11)}
        <ImageView android:id="@+id/add" android:layout_width="48dp" android:layout_height="48dp" android:padding="4dp"
            android:src="@drawable/plus_bg" android:contentDescription="+"/>
    </LinearLayout>
</LinearLayout>
<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:paddingTop="4dp">
    {text("city", 12, 'android:paddingEnd="8dp"')}
    <TextClock {WRAP} android:format12Hour="a · EEE, d MMM" android:format24Hour="EEE, d MMM"
        android:textSize="12sp" android:textColor="@color/muted"/>
</LinearLayout>
'''

base = (M / "res/layout/widget.xml").read_text(encoding="utf-8")
base = base.replace('android:orientation="vertical" android:padding="14dp"',
                    'android:id="@+id/root" android:orientation="vertical" android:padding="14dp"', 1)
head = base[:base.index('<LinearLayout android:layout_width="match_parent"')]
tail = base[base.index('<TextView android:id="@+id/empty"'):]
for name, left in styles.items():
    xml = head + header(left) + tail
    cut = xml.index('<LinearLayout android:id="@+id/row0"')
    for tone, main, muted, accent in (("light", "#FFFFFF", "#E6FFFFFF", "#C2B5FF"), ("dark", "#1B1B1F", "#55585E", "#5B5BD6")):
        shadow = ' android:shadowColor="#99000000" android:shadowRadius="6"' if tone == "light" else ""
        top = xml[:cut].replace('android:textColor="@color/text"', f'android:textColor="{main}"{shadow}')
        top = top.replace('android:textColor="@color/muted"', f'android:textColor="{muted}"{shadow}').replace("@color/accent", accent)
        w(M / f"res/layout/w_{name}_{tone}.xml", top + xml[cut:])

look = (K / "Look.kt").read_text(encoding="utf-8")
if "w_pill_light" not in look:
    a, b = look.index("    private fun flip("), look.index("        val v = RemoteViews(")
    look = look[:a] + '''    private fun style(c: Context) = prefs(c).getString("style", "flip")!!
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
''' + look[b:]
    look = look.replace('↑${deg(w[3])}\\n↓', '↑${deg(w[3])}  ↓')
    w(K / "Look.kt", look)

wx = K / "Weather.kt"
t = wx.read_text(encoding="utf-8")
if "val saved" not in t:
    assert "val place = get(" in t
    w(wx, t.replace("val place = get(", '''val saved = Look.prefs(c).getString("place", null)?.split('\\t')
        val place = if (saved != null) JSONObject().put("name", saved[0])
            .put("latitude", saved[1].toDouble()).put("longitude", saved[2].toDouble())
        else get(''', 1))

w(K / "Settings.kt", r'''
package com.reloggy

import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import java.net.URL
import java.net.URLEncoder
import kotlinx.coroutines.*
import org.json.JSONObject

private data class City(val label: String, val name: String, val lat: Double, val lon: Double)

private fun search(query: String): List<City> {
    val url = "https://geocoding-api.open-meteo.com/v1/search?count=6&language=ru&name=" +
        URLEncoder.encode(query, "UTF-8")
    val a = JSONObject(URL(url).readText()).optJSONArray("results") ?: return emptyList()
    return (0 until a.length()).map { a.getJSONObject(it) }.map { o ->
        val label = listOf("name", "admin1", "country").map { o.optString(it) }
            .filter { it.isNotEmpty() }.joinToString(", ")
        City(label, o.getString("name"), o.getDouble("latitude"), o.getDouble("longitude"))
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun WidgetSettings() {
    val c = LocalContext.current
    val prefs = Look.prefs(c)
    var open by remember { mutableStateOf(false) }
    var bg by remember { mutableStateOf(prefs.getString("bg", "clear")!!) }
    var style by remember { mutableStateOf(prefs.getString("style", "flip")!!) }
    var query by remember { mutableStateOf(prefs.getString("city", "")!!) }
    var found by remember { mutableStateOf(listOf<City>()) }
    var typing by remember { mutableStateOf(false) }

    LaunchedEffect(query, typing) {
        found = emptyList()
        if (typing && query.trim().length >= 2) {
            delay(400)
            found = withContext(Dispatchers.IO) { runCatching { search(query.trim()) }.getOrDefault(emptyList()) }
        }
    }

    fun save(key: String, value: String) {
        prefs.edit().putString(key, value).apply()
        ClockWidget.refresh(c)
    }

    @Composable
    fun Choice(options: List<Pair<String, String>>, value: String, pick: (String) -> Unit) {
        Row(Modifier.horizontalScroll(rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            options.forEach { (id, name) ->
                FilterChip(selected = value == id, onClick = { pick(id) }, label = { Text(name) })
            }
        }
    }

    FilledTonalButton(onClick = { open = true }) { Text("Настроить виджет") }
    if (open) ModalBottomSheet(onDismissRequest = { open = false }) {
        Column(Modifier.verticalScroll(rememberScrollState()).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Text("Часы", style = MaterialTheme.typography.titleMedium)
            Choice(listOf("flip" to "Flip", "pill" to "Капсула", "bubble" to "Круги",
                "stack" to "Колонка", "classic" to "Классика"), style) { style = it; save("style", it) }
            Text("Фон", style = MaterialTheme.typography.titleMedium)
            Choice(listOf("clear" to "Прозрачный", "white" to "Белый", "black" to "Чёрный"), bg) { bg = it; save("bg", it) }
            ExposedDropdownMenuBox(expanded = found.isNotEmpty(), onExpandedChange = {}) {
                OutlinedTextField(
                    query, { query = it; typing = true },
                    label = { Text("Город для погоды") }, singleLine = true,
                    modifier = Modifier.fillMaxWidth().menuAnchor(MenuAnchorType.PrimaryEditable)
                )
                ExposedDropdownMenu(expanded = found.isNotEmpty(), onDismissRequest = { found = emptyList() }) {
                    found.forEach { city ->
                        DropdownMenuItem(text = { Text(city.label) }, onClick = {
                            typing = false
                            query = city.name
                            prefs.edit().remove("wx")
                                .putString("place", "${city.name}\t${city.lat}\t${city.lon}").apply()
                            save("city", city.name)
                            WeatherWorker.now(c)
                        })
                    }
                }
            }
            Text("Погода: Open-Meteo.com (CC BY 4.0)", style = MaterialTheme.typography.bodySmall)
        }
    }
}
''')

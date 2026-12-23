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
    val url = "https://geocoding-api.open-meteo.com/v1/search?count=6&language=${L.lang}&name=" +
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

    FilledTonalButton(onClick = { open = true }) { Text(L.t("settings")) }
    if (open) ModalBottomSheet(onDismissRequest = { open = false }) {
        Column(Modifier.verticalScroll(rememberScrollState()).padding(24.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Choice(L.codes.zip(L.names), L.lang) {
                save("lang", it)
                (c as android.app.Activity).recreate()
            }
            Text(L.t("layout"), style = MaterialTheme.typography.titleMedium)
            var layout by remember { mutableStateOf(prefs.getString("layout", "top")!!) }
            Choice(listOf("top" to L.t("top"), "side" to L.t("side")), layout) { layout = it; save("layout", it) }
            Text(L.t("clock"), style = MaterialTheme.typography.titleMedium)
            Choice(listOf("flip" to "Flip", "pill" to "Pill", "bubble" to "Bubbles",
                "stack" to "Stack", "classic" to "Classic"), style) { style = it; save("style", it) }
            Text(L.t("bg"), style = MaterialTheme.typography.titleMedium)
            Choice(listOf("clear" to L.t("clear"), "white" to L.t("white"), "black" to L.t("black")), bg) { bg = it; save("bg", it) }
            ExposedDropdownMenuBox(expanded = found.isNotEmpty(), onExpandedChange = {}) {
                OutlinedTextField(
                    query, { query = it; typing = true },
                    label = { Text(L.t("city")) }, singleLine = true,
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
            Text("Open-Meteo.com (CC BY 4.0)", style = MaterialTheme.typography.bodySmall)
        }
    }
}

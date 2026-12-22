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

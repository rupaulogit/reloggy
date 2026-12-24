package com.reloggy

import android.content.Intent
import android.provider.CalendarContract
import android.speech.RecognizerIntent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.border
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import java.time.*
import java.time.format.DateTimeFormatter

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun QuickAdd(title: String, onTitle: (String) -> Unit, busy: Boolean, focus: FocusRequester,
             onSave: (String, LocalDate?) -> Unit) {
    val context = LocalContext.current
    var date by remember { mutableStateOf<LocalDate?>(null) }
    var time by remember { mutableStateOf<LocalTime?>(null) }
    var pickDate by remember { mutableStateOf(false) }
    var pickTime by remember { mutableStateOf(false) }
    val today = LocalDate.now()
    val parsed = SmartAdd.parse(title)
    val voice = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { r ->
        r.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()?.let(onTitle)
    }
    LaunchedEffect(title.isEmpty()) { if (title.isEmpty()) { date = null; time = null } }
    if (pickDate) {
        val state = rememberDatePickerState()
        DatePickerDialog({ pickDate = false }, confirmButton = {
            TextButton({
                state.selectedDateMillis?.let { date = LocalDate.ofEpochDay(it / 86400000) }
                pickDate = false
            }) { Text("OK") }
        }) { DatePicker(state) }
    }
    if (pickTime) {
        val state = rememberTimePickerState(12, 0, true)
        AlertDialog({ pickTime = false }, confirmButton = {
            TextButton({ time = LocalTime.of(state.hour, state.minute); pickTime = false }) { Text("OK") }
        }, text = { TimePicker(state) })
    }
    fun short(d: LocalDate) = d.format(DateTimeFormatter.ofPattern("d MMM", L.locale))

    @Composable
    fun RowScope.chip(on: Boolean, text: String, click: () -> Unit) = FilterChip(
        on, click, { Text(text, Modifier.fillMaxWidth(), textAlign = TextAlign.Center, maxLines = 1) },
        modifier = Modifier.weight(1f).height(48.dp), shape = RoundedCornerShape(12.dp)
    )
    val gradient = Brush.linearGradient(listOf(Color(0xFF4285F4), Color(0xFF9B72CB), Color(0xFFD96570)))
    val gap = Arrangement.spacedBy(8.dp)

    Column(Modifier.fillMaxWidth(), verticalArrangement = gap) {
        TextField(
            title, onTitle, placeholder = { Text(L.t("hint")) }, maxLines = 3,
            trailingIcon = {
                IconButton({
                    val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                        .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                        .putExtra(RecognizerIntent.EXTRA_LANGUAGE, L.locale.toLanguageTag())
                    runCatching { voice.launch(i) }
                }, Modifier.semantics { contentDescription = L.t("voice") }) { Text("🎙") }
            },
            colors = TextFieldDefaults.colors(focusedIndicatorColor = Color.Transparent,
                unfocusedIndicatorColor = Color.Transparent),
            shape = RoundedCornerShape(16.dp),
            modifier = Modifier.fillMaxWidth().border(2.dp, gradient, RoundedCornerShape(16.dp))
                .focusRequester(focus)
        )
        Text(L.t("date"), style = MaterialTheme.typography.labelLarge)
        val days = listOf(today to "today", today.plusDays(1) to "tomorrow", today.plusWeeks(1) to "week")
        Row(horizontalArrangement = gap) {
            days.take(2).forEach { (d, key) -> chip(date == d, L.t(key)) { date = if (date == d) null else d } }
        }
        Row(horizontalArrangement = gap) {
            val (d, key) = days[2]
            chip(date == d, L.t(key)) { date = if (date == d) null else d }
            val custom = date?.takeIf { picked -> days.none { it.first == picked } }
            chip(custom != null, "📅 " + (custom?.let(::short) ?: L.t("date"))) { pickDate = true }
        }
        Text(L.t("time"), style = MaterialTheme.typography.labelLarge)
        Row(horizontalArrangement = gap) {
            val presets = listOf(9, 12, 18).map { LocalTime.of(it, 0) }
            presets.forEach { chip(time == it, it.toString()) { time = if (time == it) null else it } }
            val custom = time?.takeIf { it !in presets }
            chip(custom != null, custom?.toString() ?: "⏰") { pickTime = true }
        }
        if (time != null) Text(L.t("note"), style = MaterialTheme.typography.bodySmall)
        else if (date == null) parsed.due?.let { Text("${parsed.title} → ${short(it)}") }

        Button(enabled = !busy && title.isNotBlank(), modifier = Modifier.fillMaxWidth().height(52.dp),
            shape = RoundedCornerShape(16.dp), onClick = {
                var name = if (date == null) parsed.title else title.trim()
                var due = date ?: parsed.due
                val at = time
                if (name.isNotEmpty() && at != null) {
                    val day = due ?: today
                    due = day
                    val start = day.atTime(at).atZone(ZoneId.systemDefault()).toInstant().toEpochMilli()
                    runCatching {
                        context.startActivity(Intent(Intent.ACTION_INSERT, CalendarContract.Events.CONTENT_URI)
                            .putExtra(CalendarContract.Events.TITLE, name)
                            .putExtra(CalendarContract.EXTRA_EVENT_BEGIN_TIME, start))
                    }
                    name = "$name · $at"
                }
                onSave(name, due)
            }) { Text(L.t("addtask")) }
        TextButton({ onSave("", null) }, enabled = !busy, modifier = Modifier.align(Alignment.CenterHorizontally)) {
            Text("↻ " + L.t("refresh"))
        }
    }
}

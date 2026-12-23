package com.reloggy

import android.content.Intent
import android.provider.CalendarContract
import android.speech.RecognizerIntent
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.rememberScrollState
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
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
    fun chips(content: @Composable RowScope.() -> Unit) =
        Row(Modifier.horizontalScroll(rememberScrollState()), Arrangement.spacedBy(8.dp), content = content)

    OutlinedTextField(title, onTitle, placeholder = { Text(L.t("new")) },
        modifier = Modifier.fillMaxWidth().focusRequester(focus))
    chips {
        listOf(today to "today", today.plusDays(1) to "tomorrow", today.plusWeeks(1) to "week").forEach { (d, key) ->
            FilterChip(date == d, { date = if (date == d) null else d }, { Text(L.t(key)) })
        }
        FilterChip(date != null, { pickDate = true }, { Text("📅 " + (date?.let(::short) ?: L.t("date"))) })
    }
    chips {
        listOf(9, 12, 18).map { LocalTime.of(it, 0) }.forEach {
            FilterChip(time == it, { time = if (time == it) null else it }, { Text(it.toString()) })
        }
        FilterChip(time != null, { pickTime = true }, { Text("⏰ " + (time?.toString() ?: L.t("time"))) })
    }
    if (time != null) Text(L.t("note"), style = MaterialTheme.typography.bodySmall)
    else if (date == null) parsed.due?.let { Text("${parsed.title} → ${short(it)}") }

    Row(Modifier.fillMaxWidth(), Arrangement.SpaceBetween) {
        TextButton({
            val i = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
                .putExtra(RecognizerIntent.EXTRA_LANGUAGE, L.locale.toLanguageTag())
            runCatching { voice.launch(i) }
        }) { Text("🎙 " + L.t("voice")) }
        Button(enabled = !busy, onClick = {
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
        }) { Text(L.t(if (title.isBlank()) "refresh" else "save")) }
    }
}

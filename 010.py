"""Reloggy 010: 7 языков, макет с задачами справа, быстрое добавление."""
import pathlib, re

M = pathlib.Path("app/src/main")
K = M / "java/com/reloggy"

def rep(name, pairs):
    p = K / name
    t = p.read_text(encoding="utf-8")
    for old, new in pairs:
        assert old in t, f"Не найдено в {name}: {old}"
        t = t.replace(old, new)
    p.write_text(t, encoding="utf-8")

assert not (K / "L.kt").exists(), "010 уже применён"

TABLE = """synced|Синхронизировано|Synced|Sincronizado|Sincronizado|Synchronisiert|Sincronizzato|Synchronisé
fail|Не удалось обновить|Update failed|Falha ao atualizar|Error al actualizar|Aktualisierung fehlgeschlagen|Aggiornamento non riuscito|Échec de la mise à jour
partial|Задача сохранена, но список не обновлён|Task saved, list not refreshed|Tarefa salva, lista não atualizada|Tarea guardada, lista sin actualizar|Aufgabe gespeichert, Liste nicht aktualisiert|Attività salvata, elenco non aggiornato|Tâche enregistrée, liste non actualisée
unsure|Нет подтверждения. Проверь список|Not confirmed. Check the list|Sem confirmação. Confira a lista|Sin confirmación. Revisa la lista|Nicht bestätigt. Liste prüfen|Non confermato. Controlla l’elenco|Non confirmé. Vérifiez la liste
login|Ошибка входа|Sign-in failed|Falha no login|Error de acceso|Anmeldung fehlgeschlagen|Accesso non riuscito|Échec de la connexion
off|Google Tasks отключён|Google Tasks disconnected|Google Tasks desconectado|Google Tasks desconectado|Google Tasks getrennt|Google Tasks disconnesso|Google Tasks déconnecté
wait|Дождись отправки отметок|Wait for pending updates|Aguarde o envio|Espera el envío|Auf Übertragung warten|Attendi l’invio|Attendez l’envoi
connect|Подключить Google Tasks|Connect Google Tasks|Conectar Google Tasks|Conectar Google Tasks|Google Tasks verbinden|Collega Google Tasks|Connecter Google Tasks
done|Всё сделано ✨|All done ✨|Tudo feito ✨|Todo hecho ✨|Alles erledigt ✨|Tutto fatto ✨|Tout est fait ✨
sending|отправляется|sending|enviando|enviando|wird gesendet|invio|envoi
setcity|Укажи город|Set a city|Escolha a cidade|Elige una ciudad|Stadt wählen|Scegli la città|Choisir une ville
today|Сегодня|Today|Hoje|Hoy|Heute|Oggi|Aujourd’hui
tomorrow|Завтра|Tomorrow|Amanhã|Mañana|Morgen|Domani|Demain
week|Через неделю|Next week|Em uma semana|En una semana|In einer Woche|Tra una settimana|Dans une semaine
nodate|Без даты|No date|Sem data|Sin fecha|Ohne Datum|Senza data|Sans date
date|Дата|Date|Data|Fecha|Datum|Data|Date
time|Время|Time|Hora|Hora|Uhrzeit|Ora|Heure
overdue|просрочено|overdue|atrasada|atrasada|überfällig|scaduta|en retard
new|Новая задача|New task|Nova tarefa|Nueva tarea|Neue Aufgabe|Nuova attività|Nouvelle tâche
save|Сохранить|Save|Salvar|Guardar|Speichern|Salva|Enregistrer
refresh|Обновить|Refresh|Atualizar|Actualizar|Aktualisieren|Aggiorna|Actualiser
voice|Надиктовать|Dictate|Ditar|Dictar|Diktieren|Detta|Dicter
lists|Выбрать список|Choose list|Escolher lista|Elegir lista|Liste wählen|Scegli elenco|Choisir la liste
disconnect|Отключить|Disconnect|Desconectar|Desconectar|Trennen|Disconnetti|Déconnecter
settings|Настроить виджет|Widget settings|Ajustar widget|Ajustes del widget|Widget anpassen|Personalizza widget|Régler le widget
clock|Часы|Clock|Relógio|Reloj|Uhr|Orologio|Horloge
bg|Фон|Background|Fundo|Fondo|Hintergrund|Sfondo|Fond
clear|Прозрачный|Transparent|Transparente|Transparente|Transparent|Trasparente|Transparent
white|Белый|White|Branco|Blanco|Weiß|Bianco|Blanc
black|Чёрный|Black|Preto|Negro|Schwarz|Nero|Noir
city|Город для погоды|Weather city|Cidade do clima|Ciudad del tiempo|Wetterort|Città meteo|Ville météo
layout|Макет|Layout|Layout|Diseño|Layout|Layout|Disposition
top|Задачи снизу|Tasks below|Tarefas abaixo|Tareas abajo|Aufgaben unten|Attività sotto|Tâches en bas
side|Задачи справа|Tasks right|Tarefas à direita|Tareas a la derecha|Aufgaben rechts|Attività a destra|Tâches à droite
note|Время добавится в название, откроется календарь для напоминания|Time goes into the title; Calendar opens for a reminder|A hora vai no título; a Agenda abre para o lembrete|La hora va en el título; se abre Calendar para el aviso|Zeit kommt in den Titel; Kalender öffnet für die Erinnerung|L’ora va nel titolo; si apre Calendar per il promemoria|L’heure va dans le titre ; l’agenda s’ouvre pour le rappel"""

(K / "L.kt").write_text('''package com.reloggy

import android.content.Context
import java.util.Locale

object L {
    val codes = listOf("ru", "en", "pt", "es", "de", "it", "fr")
    val names = listOf("Русский", "English", "Português (BR)", "Español", "Deutsch", "Italiano", "Français")
    @Volatile var lang = "en"
    val locale: Locale get() = Locale.forLanguageTag(if (lang == "pt") "pt-BR" else lang)

    fun load(c: Context) {
        val system = Locale.getDefault().language
        lang = Look.prefs(c).getString("lang", null) ?: if (system in codes) system else "en"
    }

    fun t(key: String) = table.getValue(key)[codes.indexOf(lang)]

    private val table = """
''' + TABLE + '''
""".trim().lines().map { it.split('|') }.associate { it[0] to it.drop(1) }
}
''', encoding="utf-8")

def q(k): return f'L.t("{k}")'

rep("MainActivity.kt", [
    ('"Вход не выполнен"', q("login")), ('"Ошибка входа: ${it.message}"', q("login")),
    ('"Синхронизировано"', q("synced")), ('"Задача сохранена, но список не обновлён"', q("partial")),
    ('"Нет подтверждения. Проверь список перед повтором"', q("unsure")),
    ('"Не удалось обновить: ${e.message}"', q("fail")), ('"Дождись отправки отметок"', q("wait")),
    ('"Google Tasks отключён"', q("off")),
    ("super.onCreate(savedInstanceState)", "super.onCreate(savedInstanceState)\n        L.load(this)"),
])
p = K / "MainActivity.kt"
t = p.read_text(encoding="utf-8")
p.write_text(t[:t.index("            SmartRow(")] + '''            QuickAdd(title, { title = it }, busy, focus) { name, due ->
                if (name.isEmpty()) sync() else sync(name, due)
            }
        }
    }
}
''', encoding="utf-8")

rep("ClockWidget.kt", [
    ('"Нажми, чтобы подключить Google Tasks"', q("connect")), ('"Всё сделано ✨"', q("done")),
    ('"отправляется"', q("sending")),
    ("((height - Look.header(c)) / 52).coerceIn(0, 6)", "Look.count(c, height)"),
    ('if (intent.action == "done")', 'if (intent.action == "date") refresh(context)\n        else if (intent.action == "done")'),
    ("val manager = AppWidgetManager.getInstance(c)\n", '''val manager = AppWidgetManager.getInstance(c)
            L.load(c)
            val midnight = java.time.LocalDate.now().plusDays(1)
                .atStartOfDay(java.time.ZoneId.systemDefault()).toInstant().toEpochMilli()
            c.getSystemService(android.app.AlarmManager::class.java).set(
                android.app.AlarmManager.RTC, midnight + 1000,
                PendingIntent.getBroadcast(c, 9, Intent(c, ClockWidget::class.java).setAction("date"), FLAGS))
'''),
])
rep("SyncWorker.kt", [("val token = auth.accessToken", "val token = auth.accessToken\n        L.load(applicationContext)")])
rep("TasksApi.kt", [
    ('"сегодня"', q("today")), ('"завтра"', q("tomorrow")), ('"просрочено"', q("overdue")),
    ('ofPattern("d MMM")', 'ofPattern("d MMM", L.locale)'),
])
rep("SmartAdd.kt", [
    ('"сегодня|today"', '"сегодня|today|hoje|hoy|heute|oggi|aujourd’hui"'),
    ('"завтра|tomorrow"', '"завтра|tomorrow|amanhã|mañana|morgen|domani|demain"'),
])
rep("Weather.kt", [("language=ru&", "language=${L.lang}&")])
rep("AccountRow.kt", [('"Выбрать список"', q("lists")), ('"Отключить"', q("disconnect"))])
rep("Settings.kt", [
    ("language=ru&", "language=${L.lang}&"),
    *[(f'"{ru}"', q(k)) for ru, k in [("Настроить виджет", "settings"), ("Часы", "clock"), ("Фон", "bg"),
      ("Прозрачный", "clear"), ("Белый", "white"), ("Чёрный", "black"), ("Город для погоды", "city")]],
    ('"Капсула"', '"Pill"'), ('"Круги"', '"Bubbles"'), ('"Колонка"', '"Stack"'), ('"Классика"', '"Classic"'),
    ('"Погода: Open-Meteo.com (CC BY 4.0)"', '"Open-Meteo.com (CC BY 4.0)"'),
    (f'            Text({q("clock")}', f'''            Choice(L.codes.zip(L.names), L.lang) {{
                save("lang", it)
                (c as android.app.Activity).recreate()
            }}
            Text({q("layout")}, style = MaterialTheme.typography.titleMedium)
            var layout by remember {{ mutableStateOf(prefs.getString("layout", "top")!!) }}
            Choice(listOf("top" to {q("top")}, "side" to {q("side")}), layout) {{ layout = it; save("layout", it) }}
            Text({q("clock")}'''),
])

rep("Look.kt", [
    ('"Укажи город в приложении"', q("setcity")),
    ('style(c) != "classic"', 'side(c) || style(c) != "classic"'),
    ("when (style(c)) {", 'when (if (side(c)) "side" else style(c)) {\n            "side" -> R.layout.w_side_light to R.layout.w_side_dark'),
    ("        return v\n", '''        val time = if (android.text.format.DateFormat.is24HourFormat(c)) "" else "a · "
        v.setTextViewText(R.id.date, java.time.LocalDateTime.now()
            .format(java.time.format.DateTimeFormatter.ofPattern(time + "EEE, d MMM", L.locale)))
        return v
'''),
    ("    fun views(c: Context)", '''    private fun side(c: Context) = prefs(c).getString("layout", "top") == "side"
    fun count(c: Context, height: Int) =
        if (side(c)) 3 else ((height - header(c)) / 52).coerceIn(0, 6)

    fun views(c: Context)'''),
])

# Боковой макет: часы слева, 3 задачи справа, ниже погода и дата
base = (M / "res/layout/widget.xml").read_text(encoding="utf-8")
base = base.replace('android:orientation="vertical" android:padding="14dp"',
                    'android:id="@+id/root" android:orientation="vertical" android:padding="12dp"', 1)
head = base[:base.index('<LinearLayout android:layout_width="match_parent"')]
rows = "".join(re.search(rf'<LinearLayout android:id="@\+id/row{i}".*?</LinearLayout>', base, re.S)[0] for i in range(3))
rows = rows.replace('"48dp"', '"40dp"')
WRAP = 'android:layout_width="wrap_content" android:layout_height="wrap_content"'
clock = lambda a, b, color: f'<TextClock {WRAP} android:format12Hour="{a}" android:format24Hour="{b}" android:textSize="52dp" android:textColor="{color}" android:includeFontPadding="false" android:fontFamily="@font/poppins_medium"/>'
text = lambda i, extra="": f'<TextView android:id="@+id/{i}" {WRAP} android:textSize="13sp" android:maxLines="1" android:paddingEnd="8dp" android:textColor="@color/text" {extra}/>'
for tone, main, accent in (("light", "#FFFFFF", "#C2B5FF"), ("dark", "#1B1B1F", "#5B5BD6")):
    body = f'''<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center_vertical">
    <LinearLayout android:id="@+id/clock" {WRAP} android:orientation="vertical" android:paddingEnd="12dp">
        {clock("h", "HH", "@color/text")}{clock("mm", "mm", accent)}</LinearLayout>
    <LinearLayout android:layout_width="0dp" android:layout_weight="1" android:layout_height="wrap_content" android:orientation="vertical">
        <TextView android:id="@+id/empty" {WRAP} android:textSize="13sp" android:textColor="@color/text"/>
        {rows.replace("@color/text", "@color/__row")}</LinearLayout>
</LinearLayout>
<LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:gravity="center_vertical">
    <ImageView android:id="@+id/wx" android:layout_width="32dp" android:layout_height="32dp"/>
    {text("temp")}{text("range")}
    <LinearLayout android:layout_width="0dp" android:layout_weight="1" android:layout_height="wrap_content" android:orientation="vertical">
        {text("date")}{text("city")}</LinearLayout>
    <ImageView android:id="@+id/add" android:layout_width="48dp" android:layout_height="48dp" android:padding="4dp" android:src="@drawable/plus_bg" android:contentDescription="+"/>
</LinearLayout></LinearLayout>'''
    body = body.replace("@color/text", main).replace("@color/__row", "@color/text")
    (M / f"res/layout/w_side_{tone}.xml").write_text(head + body, encoding="utf-8")

# Дата на выбранном языке: TextClock -> TextView
def dated(m):
    tag = re.sub(r'android:format(12|24)Hour="[^"]*"', "", m[0])
    return tag.replace("<TextClock", '<TextView android:id="@+id/date"')
for f in (M / "res/layout").glob("w_*.xml"):
    f.write_text(re.sub(r'<TextClock\b[^>]*?d MMM[^>]*?/>', dated, f.read_text(encoding="utf-8")), encoding="utf-8")

(K / "QuickAdd.kt").write_text(r'''package com.reloggy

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
''', encoding="utf-8")
(K / "SmartRow.kt").unlink(missing_ok=True)
print("010 применён")

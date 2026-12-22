"""Reloggy 006: Smart Add, голосовой ввод, тесты парсера."""
import pathlib

def w(path, text):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("+", p)

def patch(path, old, new):
    p = pathlib.Path(path)
    t = p.read_text(encoding="utf-8")
    if new not in t:
        assert old in t, f"Не найдено в {p}: {old}"
        p.write_text(t.replace(old, new, 1), encoding="utf-8")

SRC = "app/src/main/java/com/reloggy/"

w(SRC + "SmartAdd.kt", r'''
package com.reloggy

import java.time.DayOfWeek
import java.time.LocalDate
import java.time.temporal.TemporalAdjusters

data class Parsed(val title: String, val due: LocalDate?)

object SmartAdd {
    private val ru = "января февраля марта апреля мая июня июля августа сентября октября ноября декабря".split(" ")
    private val en = "january february march april may june july august september october november december".split(" ")
    private val weekdays = listOf(
        "понедельник|monday", "вторник|tuesday", "среду|wednesday", "четверг|thursday",
        "пятницу|friday", "субботу|saturday", "воскресенье|sunday"
    )

    private fun rx(body: String) = Regex("(?<!\\S)(?:$body)(?!\\S)", RegexOption.IGNORE_CASE)

    fun parse(text: String, today: LocalDate = LocalDate.now()): Parsed {
        fun result(m: MatchResult, date: LocalDate): Parsed {
            val title = text.removeRange(m.range).replace(Regex("\\s+"), " ").trim()
            return if (title.isEmpty()) Parsed(text.trim(), null) else Parsed(title, date)
        }
        listOf("послезавтра" to 2L, "сегодня|today" to 0L, "завтра|tomorrow" to 1L).forEach { (words, days) ->
            rx(words).find(text)?.let { return result(it, today.plusDays(days)) }
        }
        weekdays.forEachIndexed { i, names ->
            rx("(?:в |во |next |on )(?:$names)").find(text)?.let {
                return result(it, today.with(TemporalAdjusters.next(DayOfWeek.of(i + 1))))
            }
        }
        fun date(m: MatchResult, day: String, month: Int): Parsed? = runCatching {
            var d = LocalDate.of(today.year, month, day.toInt())
            if (d < today) d = d.plusYears(1)
            result(m, d)
        }.getOrNull()
        rx("(\\d{1,2}) (${ru.joinToString("|")})").find(text)?.let { m ->
            date(m, m.groupValues[1], ru.indexOf(m.groupValues[2].lowercase()) + 1)?.let { return it }
        }
        rx("(?:on )?(${en.joinToString("|")}) (\\d{1,2})").find(text)?.let { m ->
            date(m, m.groupValues[2], en.indexOf(m.groupValues[1].lowercase()) + 1)?.let { return it }
        }
        return Parsed(text.trim(), null)
    }
}
''')

w(SRC + "SmartRow.kt", r'''
package com.reloggy

import android.content.Intent
import android.speech.RecognizerIntent
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import java.time.format.DateTimeFormatter

@Composable
fun SmartRow(text: String, auto: Boolean, enabled: Boolean, toggle: () -> Unit, onVoice: (String) -> Unit) {
    val context = LocalContext.current
    val voice = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { r ->
        r.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()?.let(onVoice)
    }
    Column(Modifier.fillMaxWidth()) {
        val p = SmartAdd.parse(text)
        if (auto && p.due != null) {
            val date = p.due.format(DateTimeFormatter.ofPattern("d MMMM"))
            FilterChip(selected = enabled, onClick = toggle,
                label = { Text("${p.title} → $date") })
        }
        TextButton(onClick = {
            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).putExtra(
                RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            runCatching { voice.launch(intent) }.onFailure {
                Toast.makeText(context, "Голосовой ввод недоступен", Toast.LENGTH_SHORT).show()
            }
        }) { Text("🎙 Надиктовать") }
    }
}
''')

main = SRC + "MainActivity.kt"
patch(main, "var days by remember { mutableStateOf<Long?>(null) }",
      """var days by remember { mutableStateOf<Long?>(null) }
        var smart by remember { mutableStateOf(true) }
        LaunchedEffect(title.isEmpty()) { if (title.isEmpty()) smart = true }""")
patch(main, "            Row(horizontalArrangement",
      """            SmartRow(title, days == null, smart, { smart = !smart }) { title = it }
            Row(horizontalArrangement""")
patch(main, "else sync(title.trim(), days?.let { LocalDate.now().plusDays(it) })",
      """else {
                        val p = SmartAdd.parse(title)
                        if (days == null && smart && p.due != null) sync(p.title, p.due)
                        else sync(title.trim(), days?.let { LocalDate.now().plusDays(it) })
                    }""")

w("app/src/test/java/com/reloggy/SmartAddTest.kt", r'''
package com.reloggy

import java.time.LocalDate
import org.junit.Assert.assertEquals
import org.junit.Test

class SmartAddTest {
    private val today = LocalDate.of(2026, 12, 21)
    private fun check(text: String, title: String, due: LocalDate?) =
        assertEquals(Parsed(title, due), SmartAdd.parse(text, today))

    @Test fun dates() {
        check("Купить молоко завтра", "Купить молоко", today.plusDays(1))
        check("Call Alex next Monday", "Call Alex", today.plusDays(7))
        check("Submit report on June 12", "Submit report", LocalDate.of(2027, 6, 12))
        check("Позвонить маме", "Позвонить маме", null)
    }
}
''')
patch("app/build.gradle.kts", "dependencies {", 'dependencies {\n    testImplementation("junit:junit:4.13.2")')
patch(".github/workflows/build.yml", "gradle assembleDebug", "gradle testDebugUnitTest assembleDebug")

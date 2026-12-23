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
        listOf("послезавтра" to 2L, "сегодня|today|hoje|hoy|heute|oggi|aujourd’hui" to 0L, "завтра|tomorrow|amanhã|mañana|morgen|domani|demain" to 1L).forEach { (words, days) ->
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

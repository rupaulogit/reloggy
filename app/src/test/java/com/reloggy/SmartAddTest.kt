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

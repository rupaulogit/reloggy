package com.reloggy

import java.net.HttpURLConnection
import java.net.URL
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import org.json.JSONObject

object TasksApi {
    @Volatile var listId = "@default"
    private val URL_TASKS get() = "https://tasks.googleapis.com/tasks/v1/lists/$listId/tasks"

    private fun call(token: String, url: String, body: JSONObject? = null): JSONObject {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 10000
        c.readTimeout = 10000
        c.setRequestProperty("Authorization", "Bearer $token")
        try {
            if (body != null) {
                c.requestMethod = "POST"
                if (body.has("status")) c.setRequestProperty("X-HTTP-Method-Override", "PATCH")
                c.doOutput = true
                c.setRequestProperty("Content-Type", "application/json")
                c.outputStream.use { it.write(body.toString().toByteArray()) }
            }
            check(c.responseCode in 200..299) { "Ошибка Google: ${c.responseCode}" }
            return JSONObject(c.inputStream.bufferedReader().readText())
        } finally {
            c.disconnect()
        }
    }

    fun list(token: String): List<String> {
        val all = mutableListOf<JSONObject>()
        var page = ""
        do {
            val json = call(token, "$URL_TASKS?showCompleted=false&maxResults=100&pageToken=$page")
            json.optJSONArray("items")?.let { a ->
                for (i in 0 until a.length()) all.add(a.getJSONObject(i))
            }
            page = json.optString("nextPageToken")
        } while (page.isNotEmpty())
        return all.filter { !it.has("parent") }
            .sortedBy { it.optString("position") }
            .map {
                it.getString("id") + "\t" + it.optString("title").replace(Regex("[\t\n\r]"), " ") +
                    "\t" + label(it.optString("due"))
            }
    }

    private fun label(due: String): String {
        if (due.isEmpty()) return ""
        val date = LocalDate.parse(due.take(10))
        val today = LocalDate.now()
        return when {
            date == today -> L.t("today")
            date == today.plusDays(1) -> L.t("tomorrow")
            date < today -> L.t("overdue")
            else -> date.format(DateTimeFormatter.ofPattern("d MMM", L.locale))
        }
    }

    fun lists(token: String): List<Pair<String, String>> {
        val a = call(token, "https://tasks.googleapis.com/tasks/v1/users/@me/lists?maxResults=100")
            .getJSONArray("items")
        return (0 until a.length()).map { a.getJSONObject(it) }
            .map { it.getString("id") to it.getString("title") }
    }

    fun complete(token: String, id: String) {
        call(token, "$URL_TASKS/$id", JSONObject().put("status", "completed"))
    }

    fun add(token: String, title: String, due: LocalDate?) {
        val body = JSONObject().put("title", title)
        if (due != null) body.put("due", "${due}T00:00:00.000Z")
        call(token, URL_TASKS, body)
    }
}

"""Reloggy 003: приложение и Google Tasks."""
import pathlib

def w(name, text):
    p = pathlib.Path("app/src/main/java/com/reloggy") / name
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("+", p)

w("TasksApi.kt", r'''
package com.reloggy

import java.net.HttpURLConnection
import java.net.URL
import java.time.LocalDate
import java.time.format.DateTimeFormatter
import org.json.JSONObject

object TasksApi {
    private const val URL_TASKS = "https://tasks.googleapis.com/tasks/v1/lists/@default/tasks"

    private fun call(token: String, url: String, body: JSONObject? = null): JSONObject {
        val c = URL(url).openConnection() as HttpURLConnection
        c.connectTimeout = 10000
        c.readTimeout = 10000
        c.setRequestProperty("Authorization", "Bearer $token")
        try {
            if (body != null) {
                c.requestMethod = "POST"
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
            .map { "○  " + it.optString("title") + label(it.optString("due")) }
    }

    private fun label(due: String): String {
        if (due.isEmpty()) return ""
        val date = LocalDate.parse(due.take(10))
        val today = LocalDate.now()
        return "  ·  " + when {
            date == today -> "сегодня"
            date == today.plusDays(1) -> "завтра"
            date < today -> "просрочено"
            else -> date.format(DateTimeFormatter.ofPattern("d MMM"))
        }
    }

    fun add(token: String, title: String, due: LocalDate?) {
        val body = JSONObject().put("title", title)
        if (due != null) body.put("due", "${due}T00:00:00.000Z")
        call(token, URL_TASKS, body)
    }
}
''')

w("MainActivity.kt", r'''
package com.reloggy

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.IntentSenderRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.google.android.gms.auth.api.identity.AuthorizationRequest
import com.google.android.gms.auth.api.identity.Identity
import com.google.android.gms.common.api.Scope
import java.time.LocalDate
import kotlinx.coroutines.*

class MainActivity : ComponentActivity() {
    private val scope = MainScope()
    private var token: String? = null
    private var tasks by mutableStateOf(listOf<String>())
    private var status by mutableStateOf("")
    private var busy by mutableStateOf(false)
    private var title by mutableStateOf("")

    private val consent = registerForActivityResult(
        ActivityResultContracts.StartIntentSenderForResult()
    ) { result ->
        runCatching {
            Identity.getAuthorizationClient(this)
                .getAuthorizationResultFromIntent(result.data).accessToken!!
        }.onSuccess { token = it; sync() }
            .onFailure { status = "Вход не выполнен" }
    }

    private fun connect() {
        val request = AuthorizationRequest.builder()
            .setRequestedScopes(listOf(Scope("https://www.googleapis.com/auth/tasks")))
            .build()
        Identity.getAuthorizationClient(this).authorize(request)
            .addOnSuccessListener { r ->
                if (r.hasResolution()) {
                    consent.launch(IntentSenderRequest.Builder(r.pendingIntent!!.intentSender).build())
                } else {
                    token = r.accessToken
                    sync()
                }
            }
            .addOnFailureListener { status = "Ошибка входа: ${it.message}" }
    }

    private fun sync(newTitle: String? = null, due: LocalDate? = null) {
        val t = token ?: return connect()
        if (busy) return
        busy = true
        scope.launch {
            var saved = false
            try {
                tasks = withContext(Dispatchers.IO) {
                    if (newTitle != null) {
                        TasksApi.add(t, newTitle, due)
                        saved = true
                        title = ""
                    }
                    TasksApi.list(t)
                }
                getSharedPreferences("reloggy", MODE_PRIVATE).edit()
                    .putString("tasks", tasks.take(8).joinToString("\n")).apply()
                ClockWidget.refresh(this@MainActivity)
                status = "Синхронизировано"
            } catch (e: Exception) {
                token = null
                status = if (saved) "Задача сохранена, но список не обновлён"
                else if (newTitle != null) "Нет подтверждения. Проверь список перед повтором"
                else "Не удалось обновить: ${e.message}"
            } finally {
                busy = false
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        val add = intent.getBooleanExtra("add", false)
        setContent {
            val dark = isSystemInDarkTheme()
            MaterialTheme(if (dark) darkColorScheme(
                primary = Color(0xFFA8C7FA), background = Color(0xFF131314)
            ) else lightColorScheme(primary = Color(0xFF0B57D0))) {
                Surface(Modifier.fillMaxSize()) { Screen(add) }
            }
        }
        connect()
    }

    override fun onDestroy() {
        scope.cancel()
        super.onDestroy()
    }

    @Composable
    private fun Screen(focusAdd: Boolean) {
        val focus = remember { FocusRequester() }
        var days by remember { mutableStateOf<Long?>(null) }
        LaunchedEffect(Unit) { if (focusAdd) focus.requestFocus() }
        val gradient = Brush.linearGradient(
            listOf(Color(0xFF4285F4), Color(0xFF9B72CB), Color(0xFFD96570))
        )
        Column(Modifier.safeDrawingPadding().padding(24.dp)) {
            Text("Reloggy", style = TextStyle(brush = gradient, fontSize = 40.sp))
            Text(status, color = MaterialTheme.colorScheme.onSurfaceVariant)
            LazyColumn(Modifier.weight(1f).padding(vertical = 16.dp)) {
                items(tasks) { Text(it, Modifier.padding(vertical = 12.dp), fontSize = 17.sp) }
            }
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf(null to "Без даты", 0L to "Сегодня", 1L to "Завтра").forEach { (d, label) ->
                    FilterChip(selected = days == d, onClick = { days = d }, label = { Text(label) })
                }
            }
            OutlinedTextField(
                value = title, onValueChange = { title = it },
                placeholder = { Text("Новая задача") },
                shape = RoundedCornerShape(28.dp),
                modifier = Modifier.fillMaxWidth().focusRequester(focus)
            )
            Spacer(Modifier.height(12.dp))
            Button(
                onClick = {
                    if (title.isBlank()) sync()
                    else sync(title.trim(), days?.let { LocalDate.now().plusDays(it) })
                },
                enabled = !busy,
                colors = ButtonDefaults.buttonColors(containerColor = Color.Transparent),
                modifier = Modifier.fillMaxWidth().height(52.dp)
                    .background(gradient, RoundedCornerShape(26.dp))
            ) {
                Text(if (title.isBlank()) "Обновить" else "Сохранить", color = Color.White)
            }
        }
    }
}
''')

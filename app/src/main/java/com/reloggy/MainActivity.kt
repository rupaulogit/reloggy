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
        getSharedPreferences("reloggy", 0).edit().remove("signedOut").apply()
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
        TasksApi.listId = getSharedPreferences("reloggy", 0).getString("list", "@default")!!
        if (getSharedPreferences("reloggy", 0).getBoolean("signedOut", false)) status = "Google Tasks отключён"
        else connect()
    }

    override fun onDestroy() {
        scope.cancel()
        super.onDestroy()
    }

    @Composable
    private fun Screen(focusAdd: Boolean) {
        val focus = remember { FocusRequester() }
        var days by remember { mutableStateOf<Long?>(null) }
        var smart by remember { mutableStateOf(true) }
        LaunchedEffect(title.isEmpty()) { if (title.isEmpty()) smart = true }
        LaunchedEffect(Unit) { if (focusAdd) focus.requestFocus() }
        val gradient = Brush.linearGradient(
            listOf(Color(0xFF4285F4), Color(0xFF9B72CB), Color(0xFFD96570))
        )
        Column(Modifier.safeDrawingPadding().padding(24.dp)) {
            Text("Reloggy", style = TextStyle(brush = gradient, fontSize = 40.sp))
            Text(status, color = MaterialTheme.colorScheme.onSurfaceVariant)
            WidgetSettings()
            AccountRow({ token }, !busy, onList = { id ->
                val prefs = getSharedPreferences("reloggy", 0)
                if (!prefs.getStringSet("done", emptySet()).isNullOrEmpty()) {
                    status = "Дождись отправки отметок"
                } else {
                    prefs.edit().putString("list", id).remove("tasks").apply()
                    TasksApi.listId = id
                    tasks = emptyList()
                    ClockWidget.refresh(this@MainActivity)
                    sync()
                }
            }, onSignOut = {
                getSharedPreferences("reloggy", 0).edit().clear().putBoolean("signedOut", true).apply()
                TasksApi.listId = "@default"
                token = null
                tasks = emptyList()
                status = "Google Tasks отключён"
                ClockWidget.refresh(this@MainActivity)
            })
            LazyColumn(Modifier.weight(1f).padding(vertical = 16.dp)) {
                items(tasks) { line ->
                    val p = line.split('\t')
                    Surface(
                        shape = RoundedCornerShape(24.dp),
                        color = MaterialTheme.colorScheme.surfaceContainerHigh,
                        modifier = Modifier.fillMaxWidth().padding(vertical = 4.dp)
                    ) {
                        Column(Modifier.padding(horizontal = 20.dp, vertical = 14.dp)) {
                            Text(p.getOrElse(1) { "" }, fontSize = 17.sp)
                            p.getOrNull(2)?.takeIf { it.isNotEmpty() }?.let {
                                Text(it, color = MaterialTheme.colorScheme.primary, fontSize = 13.sp)
                            }
                        }
                    }
                }
            }
            SmartRow(title, days == null, smart, { smart = !smart }) { title = it }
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
                    else {
                        val p = SmartAdd.parse(title)
                        if (days == null && smart && p.due != null) sync(p.title, p.due)
                        else sync(title.trim(), days?.let { LocalDate.now().plusDays(it) })
                    }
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

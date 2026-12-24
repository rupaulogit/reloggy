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
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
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
            .onFailure { status = L.t("login") }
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
            .addOnFailureListener { status = L.t("login") }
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
                status = L.t("synced")
            } catch (e: Exception) {
                token = null
                status = if (saved) L.t("partial")
                else if (newTitle != null) L.t("unsure")
                else L.t("fail")
            } finally {
                busy = false
            }
        }
    }

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        L.load(this)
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
        if (getSharedPreferences("reloggy", 0).getBoolean("signedOut", false)) status = L.t("off")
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
        Column(
            Modifier.safeDrawingPadding().verticalScroll(rememberScrollState())
                .padding(horizontal = 20.dp, vertical = 16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Column {
                Text("Reloggy", style = TextStyle(brush = gradient, fontSize = 26.sp))
                Text(status, color = MaterialTheme.colorScheme.onSurfaceVariant, fontSize = 13.sp)
            }
            Surface(shape = RoundedCornerShape(24.dp), color = MaterialTheme.colorScheme.surfaceContainer) {
              Box(Modifier.padding(start = 12.dp, end = 12.dp, top = 12.dp)) {
            AccountRow({ token }, !busy, onList = { id ->
                val prefs = getSharedPreferences("reloggy", 0)
                if (!prefs.getStringSet("done", emptySet()).isNullOrEmpty()) {
                    status = L.t("wait")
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
                status = L.t("off")
                ClockWidget.refresh(this@MainActivity)
            }, settings = { WidgetSettings(it) })
              }
            }
            QuickAdd(title, { title = it }, busy, focus) { name, due ->
                if (name.isEmpty()) sync() else sync(name, due)
            }
            tasks.forEach { line ->
                val p = line.split('\t')
                Surface(
                    shape = RoundedCornerShape(16.dp),
                    color = MaterialTheme.colorScheme.surfaceContainerHigh,
                    modifier = Modifier.fillMaxWidth()
                ) {
                    Column(Modifier.padding(horizontal = 16.dp, vertical = 12.dp)) {
                        Text(p.getOrElse(1) { "" }, fontSize = 16.sp)
                        p.getOrNull(2)?.takeIf { it.isNotEmpty() }?.let {
                            Text(it, color = MaterialTheme.colorScheme.primary, fontSize = 13.sp)
                        }
                    }
                }
            }
        }
    }
}

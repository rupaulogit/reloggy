"""Reloggy 007: выбор списка задач и отключение аккаунта."""
import pathlib

SRC = pathlib.Path("app/src/main/java/com/reloggy")

def patch(name, old, new):
    p = SRC / name
    t = p.read_text(encoding="utf-8")
    if new not in t:
        assert old in t, f"Не найдено в {p}: {old}"
        p.write_text(t.replace(old, new, 1), encoding="utf-8")
        print("~", p)

PREFS = 'getSharedPreferences("reloggy", 0)'

patch("TasksApi.kt",
      'private const val URL_TASKS = "https://tasks.googleapis.com/tasks/v1/lists/@default/tasks"',
      '''@Volatile var listId = "@default"
    private val URL_TASKS get() = "https://tasks.googleapis.com/tasks/v1/lists/$listId/tasks"''')
patch("TasksApi.kt", "fun complete(", '''fun lists(token: String): List<Pair<String, String>> {
        val a = call(token, "https://tasks.googleapis.com/tasks/v1/users/@me/lists?maxResults=100")
            .getJSONArray("items")
        return (0 until a.length()).map { a.getJSONObject(it) }
            .map { it.getString("id") to it.getString("title") }
    }

    fun complete(''')

patch("SyncWorker.kt", "val token = auth.accessToken", f'''val token = auth.accessToken
        val settings = applicationContext.{PREFS}
        TasksApi.listId = settings.getString("list", "@default")!!''')
patch("SyncWorker.kt", "if (auth.hasResolution() || token == null)",
      'if (settings.getBoolean("signedOut", false) || auth.hasResolution() || token == null)')

patch("MainActivity.kt", "private fun connect() {", f'''private fun connect() {{
        {PREFS}.edit().remove("signedOut").apply()''')
patch("MainActivity.kt", "        connect()\n    }\n\n    override fun onDestroy",
      f'''        TasksApi.listId = {PREFS}.getString("list", "@default")!!
        if ({PREFS}.getBoolean("signedOut", false)) status = "Google Tasks отключён"
        else connect()
    }}

    override fun onDestroy''')
patch("MainActivity.kt", "            LazyColumn(", '''            AccountRow({ token }, !busy, onList = { id ->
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
            LazyColumn(''')

(SRC / "AccountRow.kt").write_text(r'''package com.reloggy

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import kotlinx.coroutines.*

@Composable
fun AccountRow(token: () -> String?, enabled: Boolean, onList: (String) -> Unit, onSignOut: () -> Unit) {
    var lists by remember { mutableStateOf(listOf<Pair<String, String>>()) }
    var open by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
        Box {
            FilledTonalButton(enabled = enabled && token() != null, onClick = {
                val t = token() ?: return@FilledTonalButton
                scope.launch {
                    runCatching { withContext(Dispatchers.IO) { TasksApi.lists(t) } }
                        .onSuccess { lists = it; open = true }
                }
            }) { Text("Выбрать список") }
            DropdownMenu(open, onDismissRequest = { open = false }) {
                lists.forEach { (id, name) ->
                    DropdownMenuItem(text = { Text(name) }, onClick = { open = false; onList(id) })
                }
            }
        }
        TextButton(onClick = onSignOut, enabled = enabled) { Text("Отключить") }
    }
}
''', encoding="utf-8")
print("+ AccountRow.kt")

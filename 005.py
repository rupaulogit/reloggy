"""Reloggy 005: фоновая синхронизация, офлайн-очередь выполнения, карточки в приложении."""
import pathlib

SRC = pathlib.Path("app/src/main/java/com/reloggy")

def patch(path, old, new):
    p = pathlib.Path(path)
    text = p.read_text(encoding="utf-8")
    if new in text:
        return
    assert old in text, f"Не найдено в {p}: {old}"
    p.write_text(text.replace(old, new, 1), encoding="utf-8")
    print("~", p)

patch("app/build.gradle.kts", "dependencies {",
      'dependencies {\n    implementation("androidx.work:work-runtime-ktx:2.10.0")')

api = SRC / "TasksApi.kt"
patch(api, '.map { "○  " + it.optString("title") + label(it.optString("due")) }',
      r'''.map {
                it.getString("id") + "\t" + it.optString("title").replace(Regex("[\t\n\r]"), " ") +
                    "\t" + label(it.optString("due"))
            }''')
patch(api, 'return "  ·  " + when {', "return when {")
patch(api, 'c.requestMethod = "POST"',
      'c.requestMethod = "POST"\n                if (body.has("status")) c.setRequestProperty("X-HTTP-Method-Override", "PATCH")')
patch(api, "fun add(", '''fun complete(token: String, id: String) {
        call(token, "$URL_TASKS/$id", JSONObject().put("status", "completed"))
    }

    fun add(''')

patch(SRC / "MainActivity.kt",
      "items(tasks) { Text(it, Modifier.padding(vertical = 12.dp), fontSize = 17.sp) }",
      '''items(tasks) { line ->
                    val p = line.split('\\t')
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
                }''')

(SRC / "SyncWorker.kt").write_text(r'''package com.reloggy

import android.content.Context
import androidx.work.*
import com.google.android.gms.auth.api.identity.AuthorizationRequest
import com.google.android.gms.auth.api.identity.Identity
import com.google.android.gms.common.api.Scope
import com.google.android.gms.tasks.Tasks
import java.util.concurrent.TimeUnit

class SyncWorker(context: Context, params: WorkerParameters) : Worker(context, params) {
    override fun doWork(): Result = try {
        val request = AuthorizationRequest.builder()
            .setRequestedScopes(listOf(Scope("https://www.googleapis.com/auth/tasks")))
            .build()
        val auth = Tasks.await(Identity.getAuthorizationClient(applicationContext).authorize(request))
        val token = auth.accessToken
        if (auth.hasResolution() || token == null) Result.failure()
        else {
            val prefs = applicationContext.getSharedPreferences("reloggy", Context.MODE_PRIVATE)
            prefs.getStringSet("done", emptySet())!!.toList().forEach { id ->
                TasksApi.complete(token, id)
                edit(applicationContext) { it.remove(id) }
            }
            val list = TasksApi.list(token).take(8).joinToString("\n")
            prefs.edit().putString("tasks", list).apply()
            ClockWidget.refresh(applicationContext)
            Result.success()
        }
    } catch (e: Exception) {
        Result.retry()
    }

    companion object {
        private val online = Constraints.Builder()
            .setRequiredNetworkType(NetworkType.CONNECTED).build()

        @Synchronized
        private fun edit(c: Context, change: (MutableSet<String>) -> Unit) {
            val prefs = c.getSharedPreferences("reloggy", Context.MODE_PRIVATE)
            val set = prefs.getStringSet("done", emptySet())!!.toMutableSet()
            change(set)
            prefs.edit().putStringSet("done", set).commit()
        }

        fun complete(c: Context, id: String) {
            edit(c) { it.add(id) }
            WorkManager.getInstance(c).enqueueUniqueWork(
                "complete", ExistingWorkPolicy.APPEND_OR_REPLACE,
                OneTimeWorkRequestBuilder<SyncWorker>().setConstraints(online).build()
            )
        }

        fun schedule(c: Context) {
            WorkManager.getInstance(c).enqueueUniquePeriodicWork(
                "sync", ExistingPeriodicWorkPolicy.KEEP,
                PeriodicWorkRequestBuilder<SyncWorker>(30, TimeUnit.MINUTES)
                    .setConstraints(online).build()
            )
        }
    }
}
''', encoding="utf-8")
print("+ SyncWorker.kt")

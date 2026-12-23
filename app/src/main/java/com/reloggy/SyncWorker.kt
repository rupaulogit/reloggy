package com.reloggy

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
        L.load(applicationContext)
        val settings = applicationContext.getSharedPreferences("reloggy", 0)
        TasksApi.listId = settings.getString("list", "@default")!!
        if (settings.getBoolean("signedOut", false) || auth.hasResolution() || token == null) Result.failure()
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

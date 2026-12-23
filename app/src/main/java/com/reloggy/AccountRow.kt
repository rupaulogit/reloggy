package com.reloggy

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
            }) { Text(L.t("lists")) }
            DropdownMenu(open, onDismissRequest = { open = false }) {
                lists.forEach { (id, name) ->
                    DropdownMenuItem(text = { Text(name) }, onClick = { open = false; onList(id) })
                }
            }
        }
        TextButton(onClick = onSignOut, enabled = enabled) { Text(L.t("disconnect")) }
    }
}

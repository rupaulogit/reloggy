package com.reloggy

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import kotlinx.coroutines.*

@Composable
fun AccountRow(token: () -> String?, enabled: Boolean, onList: (String) -> Unit, onSignOut: () -> Unit,
               settings: @Composable (Modifier) -> Unit) {
    var lists by remember { mutableStateOf(listOf<Pair<String, String>>()) }
    var open by remember { mutableStateOf(false) }
    val scope = rememberCoroutineScope()
    Column(Modifier.fillMaxWidth()) {
      Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        settings(Modifier.weight(1f).height(48.dp))
        Box(Modifier.weight(1f)) {
            FilledTonalButton(modifier = Modifier.fillMaxWidth().height(48.dp), enabled = enabled && token() != null, onClick = {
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
      }
      TextButton(onClick = onSignOut, enabled = enabled, modifier = Modifier.align(Alignment.End)) { Text(L.t("disconnect")) }
    }
}

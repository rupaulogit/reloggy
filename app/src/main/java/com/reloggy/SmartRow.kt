package com.reloggy

import android.content.Intent
import android.speech.RecognizerIntent
import android.widget.Toast
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import java.time.format.DateTimeFormatter

@Composable
fun SmartRow(text: String, auto: Boolean, enabled: Boolean, toggle: () -> Unit, onVoice: (String) -> Unit) {
    val context = LocalContext.current
    val voice = rememberLauncherForActivityResult(ActivityResultContracts.StartActivityForResult()) { r ->
        r.data?.getStringArrayListExtra(RecognizerIntent.EXTRA_RESULTS)?.firstOrNull()?.let(onVoice)
    }
    Column(Modifier.fillMaxWidth()) {
        val p = SmartAdd.parse(text)
        if (auto && p.due != null) {
            val date = p.due.format(DateTimeFormatter.ofPattern("d MMMM"))
            FilterChip(selected = enabled, onClick = toggle,
                label = { Text("${p.title} → $date") })
        }
        TextButton(onClick = {
            val intent = Intent(RecognizerIntent.ACTION_RECOGNIZE_SPEECH).putExtra(
                RecognizerIntent.EXTRA_LANGUAGE_MODEL, RecognizerIntent.LANGUAGE_MODEL_FREE_FORM)
            runCatching { voice.launch(intent) }.onFailure {
                Toast.makeText(context, "Голосовой ввод недоступен", Toast.LENGTH_SHORT).show()
            }
        }) { Text("🎙 Надиктовать") }
    }
}

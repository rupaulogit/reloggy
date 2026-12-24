package com.reloggy

import android.content.Context
import java.util.Locale

object L {
    val codes = listOf("ru", "en", "pt", "es", "de", "it", "fr")
    val names = listOf("Русский", "English", "Português (BR)", "Español", "Deutsch", "Italiano", "Français")
    @Volatile var lang = "en"
    val locale: Locale get() = Locale.forLanguageTag(if (lang == "pt") "pt-BR" else lang)

    fun load(c: Context) {
        val system = Locale.getDefault().language
        lang = Look.prefs(c).getString("lang", null) ?: if (system in codes) system else "en"
    }

    fun t(key: String) = table.getValue(key)[codes.indexOf(lang)]

    private val table = """
synced|Синхронизировано|Synced|Sincronizado|Sincronizado|Synchronisiert|Sincronizzato|Synchronisé
fail|Не удалось обновить|Update failed|Falha ao atualizar|Error al actualizar|Aktualisierung fehlgeschlagen|Aggiornamento non riuscito|Échec de la mise à jour
partial|Задача сохранена, но список не обновлён|Task saved, list not refreshed|Tarefa salva, lista não atualizada|Tarea guardada, lista sin actualizar|Aufgabe gespeichert, Liste nicht aktualisiert|Attività salvata, elenco non aggiornato|Tâche enregistrée, liste non actualisée
unsure|Нет подтверждения. Проверь список|Not confirmed. Check the list|Sem confirmação. Confira a lista|Sin confirmación. Revisa la lista|Nicht bestätigt. Liste prüfen|Non confermato. Controlla l’elenco|Non confirmé. Vérifiez la liste
login|Ошибка входа|Sign-in failed|Falha no login|Error de acceso|Anmeldung fehlgeschlagen|Accesso non riuscito|Échec de la connexion
off|Google Tasks отключён|Google Tasks disconnected|Google Tasks desconectado|Google Tasks desconectado|Google Tasks getrennt|Google Tasks disconnesso|Google Tasks déconnecté
wait|Дождись отправки отметок|Wait for pending updates|Aguarde o envio|Espera el envío|Auf Übertragung warten|Attendi l’invio|Attendez l’envoi
connect|Подключить Google Tasks|Connect Google Tasks|Conectar Google Tasks|Conectar Google Tasks|Google Tasks verbinden|Collega Google Tasks|Connecter Google Tasks
done|Всё сделано ✨|All done ✨|Tudo feito ✨|Todo hecho ✨|Alles erledigt ✨|Tutto fatto ✨|Tout est fait ✨
sending|отправляется|sending|enviando|enviando|wird gesendet|invio|envoi
setcity|Укажи город|Set a city|Escolha a cidade|Elige una ciudad|Stadt wählen|Scegli la città|Choisir une ville
today|Сегодня|Today|Hoje|Hoy|Heute|Oggi|Aujourd’hui
tomorrow|Завтра|Tomorrow|Amanhã|Mañana|Morgen|Domani|Demain
week|Через неделю|Next week|Em uma semana|En una semana|In einer Woche|Tra una settimana|Dans une semaine
nodate|Без даты|No date|Sem data|Sin fecha|Ohne Datum|Senza data|Sans date
date|Дата|Date|Data|Fecha|Datum|Data|Date
time|Время|Time|Hora|Hora|Uhrzeit|Ora|Heure
overdue|просрочено|overdue|atrasada|atrasada|überfällig|scaduta|en retard
new|Новая задача|New task|Nova tarefa|Nueva tarea|Neue Aufgabe|Nuova attività|Nouvelle tâche
save|Сохранить|Save|Salvar|Guardar|Speichern|Salva|Enregistrer
refresh|Обновить|Refresh|Atualizar|Actualizar|Aktualisieren|Aggiorna|Actualiser
voice|Надиктовать|Dictate|Ditar|Dictar|Diktieren|Detta|Dicter
lists|Выбрать список|Choose list|Escolher lista|Elegir lista|Liste wählen|Scegli elenco|Choisir la liste
disconnect|Отключить|Disconnect|Desconectar|Desconectar|Trennen|Disconnetti|Déconnecter
settings|Настроить виджет|Widget settings|Ajustar widget|Ajustes del widget|Widget anpassen|Personalizza widget|Régler le widget
clock|Часы|Clock|Relógio|Reloj|Uhr|Orologio|Horloge
bg|Фон|Background|Fundo|Fondo|Hintergrund|Sfondo|Fond
clear|Прозрачный|Transparent|Transparente|Transparente|Transparent|Trasparente|Transparent
white|Белый|White|Branco|Blanco|Weiß|Bianco|Blanc
black|Чёрный|Black|Preto|Negro|Schwarz|Nero|Noir
city|Город для погоды|Weather city|Cidade do clima|Ciudad del tiempo|Wetterort|Città meteo|Ville météo
layout|Макет|Layout|Layout|Diseño|Layout|Layout|Disposition
top|Задачи снизу|Tasks below|Tarefas abaixo|Tareas abajo|Aufgaben unten|Attività sotto|Tâches en bas
side|Задачи справа|Tasks right|Tarefas à direita|Tareas a la derecha|Aufgaben rechts|Attività a destra|Tâches à droite
below|Задачи снизу|Tasks below|Tarefas abaixo|Tareas abajo|Aufgaben unten|Attività sotto|Tâches en dessous
hint|Что нужно сделать?|What do you need to do?|O que você precisa fazer?|¿Qué tienes que hacer?|Was steht an?|Cosa devi fare?|Qu’avez-vous à faire ?
addtask|Добавить задачу|Add task|Adicionar tarefa|Añadir tarea|Aufgabe hinzufügen|Aggiungi attività|Ajouter la tâche
note|Время добавится в название, откроется календарь для напоминания|Time goes into the title; Calendar opens for a reminder|A hora vai no título; a Agenda abre para o lembrete|La hora va en el título; se abre Calendar para el aviso|Zeit kommt in den Titel; Kalender öffnet für die Erinnerung|L’ora va nel titolo; si apre Calendar per il promemoria|L’heure va dans le titre ; l’agenda s’ouvre pour le rappel
""".trim().lines().map { it.split('|') }.associate { it[0] to it.drop(1) }
}

# Reloggy

Android widget: clock, weather, Google Tasks. Owner writes Russian; visual quality is priority #1.

## Save tokens
- Read only the files from the map that the task needs. Skip build output and fonts.
- Make targeted edits, never reprint whole files. Do not re-explain this document.
- Answer in Russian: result first, short.

## Rules
- Kotlin, `com.reloggy`, minSdk 26, SDK 35, AGP 8.7.3, Kotlin 2.0.21, Gradle 8.9, JDK 17.
- Widget is RemoteViews only: no WebView, JS, custom views or per-frame animation.
- UI strings go to `L.kt` in all 7 languages (ru, en, pt, es, de, it, fr).
- Google Tasks stores dates only; never claim a time is synced.
- Never print or regenerate `app/debug.keystore` (Google sign-in depends on it).
- Material 3, 48dp touch targets (side view rows are 40dp: known debt).
- Changes ship as `012.py`, `013.py`... run from repo root in Codespaces; delete after applying.

## Map (`app/src/main/java/com/reloggy/`)
- `ClockWidget.kt` rows and clicks; `Look.kt` view style, background, weather, date
- `MainActivity.kt` app and sync; `QuickAdd.kt` new task; `SmartAdd.kt` date parsing
- `Settings.kt` widget settings; `AccountRow.kt` list and disconnect
- `TasksApi.kt`, `SyncWorker.kt`, `Weather.kt`, `L.kt`
- `res/layout/w_{htc,flip,side,pill,bubble,classic}_{light,dark}.xml` (`light` = light text)

## Build
Actions > Release APK (manual): tests, debug and release APK, tag `v0.4.N`.
Local tests: `gradle testDebugUnitTest`.

## Backlog
Check side and HTC views on device; widget size variants; offline task creation without duplicates;
weekday and month parsing beyond ru/en; accessibility pass; release key and Google verification.

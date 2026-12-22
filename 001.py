"""Reloggy 001: проект, сборка APK в GitHub Actions, ключ подписи."""
import pathlib, subprocess

def w(path, text):
    p = pathlib.Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text.strip() + "\n", encoding="utf-8")
    print("+", path)

w("settings.gradle.kts", r'''
pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement { repositories { google(); mavenCentral() } }
rootProject.name = "Reloggy"
include(":app")
''')
w("build.gradle.kts", r'''
plugins {
    id("com.android.application") version "8.7.3" apply false
    id("org.jetbrains.kotlin.android") version "2.0.21" apply false
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21" apply false
}
''')
w("gradle.properties", "android.useAndroidX=true\norg.gradle.jvmargs=-Xmx2g")
w("app/build.gradle.kts", r'''
plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}
android {
    namespace = "com.reloggy"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.reloggy"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "0.1"
    }
    signingConfigs {
        getByName("debug") { storeFile = file("debug.keystore") }
    }
    buildFeatures { compose = true }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}
dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.12.01"))
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("com.google.android.gms:play-services-auth:21.3.0")
}
''')
w("app/src/main/AndroidManifest.xml", r'''
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <uses-permission android:name="android.permission.INTERNET" />
    <application android:label="Reloggy" android:icon="@drawable/ic_launcher"
        android:allowBackup="false"
        android:theme="@android:style/Theme.Material.NoActionBar">
        <activity android:name=".MainActivity" android:exported="true"
            android:windowSoftInputMode="adjustResize">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
        <receiver android:name=".ClockWidget" android:exported="true">
            <intent-filter>
                <action android:name="android.appwidget.action.APPWIDGET_UPDATE" />
            </intent-filter>
            <meta-data android:name="android.appwidget.provider"
                android:resource="@xml/clock_widget_info" />
        </receiver>
    </application>
</manifest>
''')
w(".github/workflows/build.yml", r'''
name: Build APK
on: [push, workflow_dispatch]
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with: { distribution: temurin, java-version: 17 }
      - uses: gradle/actions/setup-gradle@v4
        with: { gradle-version: '8.9' }
      - run: gradle assembleDebug
      - uses: actions/upload-artifact@v4
        with:
          name: reloggy-apk
          path: app/build/outputs/apk/debug/app-debug.apk
''')
w(".gitignore", ".gradle/\nbuild/\nlocal.properties")

# Постоянный ключ: иначе Google-вход сломается после новой сборки
ks = "app/debug.keystore"
auth = ["-keystore", ks, "-storepass", "android", "-alias", "androiddebugkey"]
if not pathlib.Path(ks).exists():
    subprocess.run(["keytool", "-genkeypair", *auth, "-keypass", "android", "-keyalg", "RSA",
                    "-keysize", "2048", "-validity", "10000", "-dname", "CN=Reloggy"], check=True)
print("\nСОХРАНИ SHA1 для Google Cloud:")
subprocess.run(["keytool", "-list", "-v", *auth], check=True)

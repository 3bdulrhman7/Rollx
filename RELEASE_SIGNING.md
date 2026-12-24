# Release signing — ROLLX

The release build is signed with a keystore that Gradle reads from
`android/key.properties`. No password is written in `build.gradle.kts`, and
`key.properties` and every `*.jks` are excluded by `android/.gitignore`, so
neither the keystore nor its password ever lands in version control.

If `android/key.properties` is missing, `flutter build apk --release` stops with
a clear error instead of quietly producing an APK signed with the debug key.

## Create your own keystore

Run this once, on your own machine, in the project root:

```bash
keytool -genkeypair -v \
  -keystore android/app/rollx-release.jks \
  -storetype JKS \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -alias rollx \
  -dname "CN=ROLLX, OU=Production, O=ROLLX, L=Zagazig, ST=Sharqia, C=EG"
```

`keytool` asks for a password twice. Choose a strong one and keep it somewhere
safe — every future update of the app must be signed with the same keystore, and
losing it means the app can only be updated by uninstalling it first.

Then create `android/key.properties`:

```properties
storePassword=THE_PASSWORD_YOU_CHOSE
keyPassword=THE_PASSWORD_YOU_CHOSE
keyAlias=rollx
storeFile=rollx-release.jks
```

`storeFile` is relative to `android/app/`.

## Build

```bash
flutter build apk --release
```

The APK lands at `build/app/outputs/flutter-apk/app-release.apk`.

## Keep these two things

1. `android/app/rollx-release.jks` — the key itself.
2. The password.

Back both up somewhere you control. Neither belongs in the repository, in a
message, or in a screenshot.

## Note on the APK in this delivery

The APK handed over with this build was signed with a generated project
keystore (`android/app/rollx-release.jks`, alias `rollx`). Its password is not
in this archive and is not in any message; it lives only in the local
`android/key.properties` on the machine that built it. If you want a key you
control end to end, run the `keytool` command above and rebuild — the source
needs no other change.

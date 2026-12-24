# ROLLX — نظام إنتاج الرول

An offline Android app for managing roll production in factories and workshops.
Every screen is in Arabic with a right-to-left layout, and nothing leaves the
phone: orders are stored locally in Hive.

## What it does

- **Dashboard** — number of orders, number of rolls, total weight and how many
  orders are still in production, plus the newest orders.
- **New / edit order** — customer, width (cm), length (m), density, colour,
  notes, date and status. Every field is validated, and numbers are accepted in
  Arabic-Indic, Eastern Arabic or Latin digits.
- **Order details** — fast weight entry: type a weight, press Enter, and the
  field clears and keeps the keyboard open for the next roll. Delete a weight,
  edit the order, delete it, change the status, or share the order summary.
- **History** — every order, newest first, with a search by customer name.
- **Settings** — theme (system / light / dark), CSV export, backup and restore.

## Data

| Item | Detail |
| --- | --- |
| Storage | Hive boxes `groups` and `settings`, on the device only |
| Statuses | قيد التنفيذ، مكتمل، تم التسليم |
| Total weight | Sum of every roll weight in the order, recalculated on each change |
| CSV | UTF-8 **with a BOM**, so Excel shows the Arabic correctly; CRLF rows |
| Backup | JSON tagged `ROLLX` with a format version, shared as a file |
| Restore | Validated completely before anything is written, then confirmed; a bad file changes nothing |

## Project layout

```
lib/
  main.dart                  start-up: Hive, stored orders, provider overrides
  app.dart                   MaterialApp, Arabic locale, RTL, theme mode
  models/production_group.dart
  data/
    group_repository.dart    Hive + in-memory implementations
    settings_repository.dart theme choice
    backup_service.dart      backup encode / strict decode
    csv_exporter.dart        CSV with BOM
    file_delivery.dart       temp file + system share sheet
  providers/app_providers.dart
  screens/                   splash, shell, dashboard, form, details, history, settings
  theme/                     colours and light/dark themes
  widgets/                   logo, stat card, status chip, order card, empty state
  utils/                     digit normalisation, formatting, validation
assets/
  fonts/Almarai-*.ttf
  branding/                  generated icon and splash art
tool/generate_branding.py    draws the icon and splash PNGs from the logo geometry
test/                        60 tests: totals, digits, CSV, backup, screens
```

## Build

```bash
flutter pub get
flutter test
flutter build apk --release
```

Release signing needs `android/key.properties`; see
[docs/RELEASE_SIGNING.md](docs/RELEASE_SIGNING.md).

## Regenerating the icon and splash

```bash
python3 tool/generate_branding.py
dart run flutter_launcher_icons
dart run flutter_native_splash:create
```

## Android

- Package: `com.rollx.production`
- Label: `ROLLX`
- Permissions: none. Export and backup files go out through the system share
  sheet, and restore reads the file the user picks in the system file picker, so
  no storage permission is requested.

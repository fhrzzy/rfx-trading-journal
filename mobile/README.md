# RFX Trading Journal — Android

Flutter Android MVP.

## Current features
- Dark trading-terminal interface.
- Dashboard: net P/L, win rate and trade totals.
- Manual XAUUSD trade recording: BUY/SELL, entry, exit, lot, net P/L, strategy and notes.
- Journal list, basic analytics and monthly activity calendar.
- Local persistence on Android using SharedPreferences.

## Build
Install Flutter stable and Android SDK, then run:

```bash
cd mobile
flutter pub get
flutter analyze
flutter test
flutter build apk --release
```

APK output: `build/app/outputs/flutter-apk/app-release.apk`.

## Limitations
This is the first local journal milestone. It does not yet connect to MT5, run an Expert Advisor, sync broker history, attach chart screenshots, or provide cloud backup. Auto-Sync requires the separate MT5 Desktop Connector EA and a reachable backend. The app never asks for an MT5 master password.

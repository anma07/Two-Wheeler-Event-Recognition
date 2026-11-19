# Ride recorder for Android

The Flutter app starts and stops a ride, displays its current status, and opens saved reports. First start the API and either the simulated or real Pi agent using the [RideControl setup guide](../RideControl/README.md).

## Files

| File | Purpose |
| --- | --- |
| [lib/main.dart](lib/main.dart) | Implements the connection form, rider details, start and stop buttons, status polling, history and report viewer. |
| [pubspec.yaml](pubspec.yaml) | Declares the Flutter dependency, Dart SDK constraint, app version and Material icon support. |
| [setup_android.sh](setup_android.sh) | Generates the Android runner, configures network permissions and fetches Flutter dependencies. |
| [README.md](README.md) | Explains how to connect a phone or emulator and build the APK. |

## Run and build

Install Flutter with Android tooling. With an Android emulator running, from the repository root:

```bash
cd Code/Deployment/mobile
bash setup_android.sh
flutter analyze
flutter run --dart-define=API_URL=http://10.0.2.2:8000
```

The script generates the Android runner for your Flutter SDK, enables Internet permission and allows HTTP for debug builds. On a USB-connected Android phone you can use `adb reverse tcp:8000 tcp:8000` and enter `http://127.0.0.1:8000` in the app. For a phone on the road use the HTTPS address of the deployed API.

Enter the value of APP_TOKEN from your local .env file. Enter a rider name and age and tap **Start Ride**. Wait for **running**, tap **Stop Ride**, then open the completed entry in **Ride history**. Close and reopen the app, reconnect and select the same report.

Build and install an APK locally from the mobile directory:

```bash
flutter build apk --debug
adb install -r build/app/outputs/flutter-apk/app-debug.apk
```

You can also run **Build ride recorder APK** from GitHub Actions after the workflow is in your repository's default branch. Download and unzip the debug APK artifact.

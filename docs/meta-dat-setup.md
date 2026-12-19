# Meta DAT setup — iOS

## User-side checklist

1. Keep the Ray-Ban Meta Gen 2 paired in the Meta AI app.
2. Open Meta AI app settings and locate the glasses/device settings.
3. Find **Developer Mode** and enable it. Meta's current FAQ identifies Developer Mode as the required path for unpublished DAT testing.
4. If the toggle is not visible, update the Meta AI app and glasses firmware, then re-check the device settings. Do not use unofficial firmware or bypass methods.
5. Confirm the exact glasses model and software version in the device's About/Version screen.
6. Report whether Developer Mode is visible/enabled and whether the app lists the glasses as connected.

## Developer prerequisites

The official Meta iOS CameraAccess sample currently specifies:
- iOS 17.2+
- Xcode 26.4+
- Swift 6.3+
- Meta Wearables Device Access Toolkit Swift Package
- A compatible Meta AI glasses device for hardware testing (MockDeviceKit can support some development tests).

Official SDK repository:
https://github.com/meta/meta-wearables-dat-ios

Official camera sample:
https://github.com/meta/meta-wearables-dat-ios/tree/main/samples/CameraAccess

## Important iOS capabilities and permissions

Follow the official CameraAccess sample and current DAT docs rather than guessing configuration. The sample describes:
- Bluetooth LE for session setup/control.
- Local Network permission and Bonjour service declaration.
- Wi-Fi/Hotspot Configuration capability for the camera stream.
- Access Wi-Fi Information entitlement where required by the sample.
- Microphone permission/background audio only if the app records glasses-microphone audio.

The camera stream uses the glasses-hosted Wi-Fi connection; it is not carried as a normal Bluetooth audio stream. If Local Network permission or the Wi-Fi join is declined, camera streaming may fail while the BLE session remains available.

## App registration

For Developer Mode, the official sample says app credentials can be omitted for local testing. For release channels/production, create an app in Wearables Developer Center and configure the app ID, client token and Apple Team ID using build settings/secrets. Never commit tokens.

## Current project status

- Meta AI app: installed (reported by user).
- Glasses: Ray-Ban Meta Gen 2 (reported by user).
- Developer Mode: unknown; waiting for user-side verification.
- Required visual modes: snapshot + live observation.

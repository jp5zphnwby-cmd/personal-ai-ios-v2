# Stitch Vision AI — architecture

## Goal

An iPhone companion app for Ray-Ban Meta Gen 2 that supports two user-controlled visual workflows:

1. **Snapshot analysis** — capture one photo from the glasses and send it to the vision model with the user's question.
2. **Live observation** — start an explicit camera session, sample frames at a configurable interval, and analyze changes or answer follow-up questions.

The app must not imply that ChatGPT can directly access the glasses camera through Bluetooth audio. Camera access is provided by Meta Wearables Device Access Toolkit (DAT); the iPhone app forwards selected images to the backend.

## System

- iOS app (SwiftUI): pairing/session UI, camera preview, capture controls, voice input/output, consent and recording indicators.
- Meta DAT iOS: device discovery/session, photo capture and camera stream.
- Vision pipeline: frame selection, resize/compression, timestamps, user prompt and optional short rolling context.
- Backend (FastAPI): authenticated API, OpenAI Responses API image analysis, rate limits, usage accounting and minimal session metadata.
- Voice: start with iOS Speech + AVAudioSession/AVSpeechSynthesizer for an inexpensive MVP; evaluate OpenAI Realtime after the camera path works.
- Persistence: local conversation history first; PostgreSQL only when cloud sync or multi-device history is required.

## Data flow

### Snapshot
1. User explicitly taps Capture or invokes an app action.
2. DAT captures a photo from the glasses.
3. App displays the captured frame and asks/accepts a question.
4. App uploads the image and prompt over HTTPS to the backend.
5. Backend calls OpenAI Responses API with image input.
6. App displays and speaks the answer through iPhone or glasses audio route.

### Live observation
1. User explicitly starts a live session.
2. DAT starts the camera preview/stream over the supported device connection.
3. App samples frames locally (initial target: one frame every 2–3 seconds; adjustable).
4. App sends only selected frames, not the raw continuous stream, to the backend.
5. Backend analyzes the frame against the user's active question and a short session summary.
6. App speaks only useful changes/answers; user can pause or stop immediately.

## Important constraints

- Ray-Ban Meta Gen 2 has no in-lens display; use audio and the iPhone screen.
- DAT camera access is separate from Bluetooth audio. The official sample requires Bluetooth LE and Wi-Fi/local-network configuration for camera streaming.
- The Meta AI app remains necessary for pairing.
- Developer Mode is required for unpublished testing. Production distribution requires a Wearables Developer Center app/release channel and Meta review.
- DAT availability is market-dependent. SDK download availability does not guarantee full device capability in every country.
- Do not record or upload continuously by default. Camera sessions require explicit user start, visible in-app state, clear stop control and privacy notice.
- Do not attempt to bypass Meta permissions, recording indicators, firmware restrictions or regional access controls.
- Never put OpenAI API keys in the iOS app. Store them only in backend environment secrets.
- Images should be processed transiently by default; retention must be an explicit setting.

## MVP acceptance criteria

- App can register/connect to Gen 2 in Developer Mode.
- User can start/end a DAT session and capture a still image.
- Captured image is previewed before upload.
- Backend returns a grounded image description/answer.
- Response is readable and can be spoken through the connected audio route.
- Live mode can be started/stopped, samples frames at a bounded interval, and exposes last-frame time and upload state.
- Network failure, permission denial, device disconnect and API errors are visible and recoverable.

## Implementation order

1. Confirm Developer Mode and DAT market access on the user's actual account/device.
2. Build the DAT camera sample path before adding AI.
3. Add snapshot upload and Responses API.
4. Add live frame sampling with strict rate/size limits.
5. Add voice input/output.
6. Add Stitch AI memory and Telegram/project tools only after the camera/vision loop is reliable.

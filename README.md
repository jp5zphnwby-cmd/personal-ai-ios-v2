# Stitch Vision AI

iPhone companion app for Ray-Ban Meta Gen 2: capture photos and selected video frames from the glasses, analyze them with ChatGPT vision, and return answers as text and speech.

## Planned capabilities

- Snapshot analysis: capture one image, ask a question, receive an AI answer.
- Live observation: explicitly start a camera session and analyze selected frames at a bounded interval.
- Voice: speak questions and hear answers through the connected audio route.
- Privacy-first behavior: explicit camera start, visible recording state, immediate stop, no continuous upload by default.

## Development status

Project foundation and technical plan are in place. Meta AI is installed and the glasses are identified as Ray-Ban Meta Gen 2. Developer Mode still needs to be verified on the user's device. A first FastAPI image-analysis backend has been added; the DAT-powered iOS camera client is the next major milestone.

## Documentation

- [Architecture and MVP criteria](docs/architecture.md)
- [Meta DAT setup and Developer Mode](docs/meta-dat-setup.md)
- [Backend API setup](backend/README.md)

## Main dependency

Meta Wearables Device Access Toolkit for iOS:
https://github.com/meta/meta-wearables-dat-ios

The camera path must be implemented through Meta's supported Device Access Toolkit. Bluetooth audio alone does not expose the glasses camera.

## Security

Do not commit API keys, access tokens, private images, or personal data. OpenAI credentials belong in backend environment secrets, never in the iOS bundle.

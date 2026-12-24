<div align="center">

# Full Duplex

A real-time, full-duplex voice chat with Gemini using your microphone and speakers.

[Overview](#overview) | [Features](#features) | [Tech Stack](#tech-stack) | [Project Structure](#project-structure) | [Getting Started](#getting-started) | [Usage](#usage) | [Available Commands](#available-commands) | [Architecture](#architecture) | [Customization](#customization)

</div>

## Overview

`duplex-try` streams microphone audio to Gemini and plays the model's spoken reply back through your speakers concurrently. It is a minimal starter for experimenting with the Gemini Live API's bidirectional audio interaction flow. It is intended for developers who want a small, readable example of full-duplex voice chat in Python.

## Features

- Real-time microphone capture via `sounddevice`
- Concurrent audio streaming and playback (full duplex)
- Gemini Live API interaction with low thinking level and configurable voice
- Configurable system instruction and audio format

## Tech Stack

| Category | Technology |
|----------|------------|
| Language | Python 3.13+ |
| SDK | Google GenAI (`google-genai`) |
| Audio I/O | SoundDevice |
| Configuration | python-dotenv |
| Package Manager | uv |
| Testing | None configured |

## Project Structure

```text
duplex-try/
├── src/
│   └── duplex_try/
│       ├── __init__.py
│       └── main.py
├── .env
├── .gitignore
├── .python-version
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- PortAudio (for `sounddevice`)
- A Gemini API key

### Installation

Clone the repository:

```bash
git clone https://github.com/username/duplex-try.git
cd duplex-try
```

Install dependencies:

```bash
uv sync
```

### Environment Variables

Copy or create the environment file:

```bash
cp .env.example .env
```

| Variable | Description | Required |
|----------|-------------|----------|
| GOOGLE_API_KEY | Gemini API key | Yes |

### Run Locally

```bash
uv run duplex-try
```

Alternatively:

```bash
uv run python -m duplex_try.main
```

Once connected, speak into your microphone. Press `Ctrl+C` to stop.

## Usage

The entry point sets up a Gemini interaction, opens the microphone (16 kHz mono) and speakers (24 kHz mono), then runs send and receive tasks until the interaction completes or you interrupt it:

```python
interaction = await client.aio.interactions.create(
    model="gemini-live-duplex-1",
    store=False,
    system_instruction="Have a natural conversation with me.",
)
```

You can change the system instruction, voice (`"Fola"`, `"en-US"`) or model in `src/duplex_try/main.py`.

## Available Commands

| Command | Description |
|---------|-------------|
| `uv sync` | Install dependencies |
| `uv run duplex-try` | Start the voice chat |
| `uv run python -m duplex_try.main` | Run the module directly |

## Architecture

1. `main()` creates a Gemini interaction with audio input/output config.
2. A `sounddevice` input callback pushes captured bytes into an `asyncio.Queue`.
3. `send_audio()` base64-encodes chunks and sends `input.audio.append` events; it pads silence if the microphone is idle.
4. `receive_audio()` decodes `output.audio.append` events into a shared playback buffer.
5. A `sounddevice` output callback drains that buffer to your speakers.

## Customization

- **Change the model or voice:** edit `model`, `system_instruction`, and `speech_config` in `src/duplex_try/main.py`.
- **Change audio formats:** adjust `samplerate`, `blocksize`, and `audio_config` consistently.
- **Add features:** modify the send/receive loops or wrap the session in your own interface.

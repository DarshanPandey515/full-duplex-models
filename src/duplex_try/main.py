import asyncio
import base64
import os
import threading

import sounddevice as sd
from dotenv import load_dotenv
from google import  genai

load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")
model = "gemini-live-duplex-1"

if not API_KEY:
    raise RuntimeError("google api key missing.")


async def main():
    
    client = genai.Client(
        api_key=API_KEY,
        http_options={"api_version":"v1beta"}
    )
    
    interaction = await client.aio.interactions.create(
        model=model, 
        store=False, 
        system_instruction="Have a natural conversation with me.",
        generation_config={
            "thinking_level": "low",
            "speech_config": [
                {
                    "voice": "Fola", 
                    "language": "en-US"
                }
            ],
            "audio_config": {"input_stream": "audio/pcm;rate=16000"},
        },
        api_version="v1beta",    
    )

    loop = asyncio.get_running_loop()
    microphone = asyncio.Queue()
    playback = bytearray()
    lock = threading.Lock()
    
    def capture(indata, frames, time_info, status):
        loop.call_soon_threadsafe(microphone.put_nowait, bytes(indata))
        
    def play(outdata, frames, time_info, status):
        size = len(outdata)
        
        with lock:
            chunk = bytes(playback[:size])
            del playback[:len(chunk)]
        
        outdata[:] = chunk.ljust(size, b"\x00")

    async with client.aio.interactions.connect(interaction.id, api_version="v1beta") as session:

        async def send_audio():
            while True:
                try:
                    chunk = await asyncio.wait_for(microphone.get(), 0.15)

                except asyncio.TimeoutError:
                    chunk = bytes(3200)

                await session.send({
                    "event_type": "input.audio.append",
                    "data": base64.b64encode(chunk).decode("ascii"),
                })

        async def receive_audio():
            async for event in session.receive():
                if event.event_type == "output.audio.append" and event.data:
                    with lock:
                        playback.extend(base64.b64decode(event.data))

                elif event.event_type == "interaction.completed":
                    return

                elif event.event_type == "error":
                    raise RuntimeError(str(event))

        with sd.RawInputStream(
            samplerate=16000, channels=1, dtype="int16",
            blocksize=1600, callback=capture,

        ), sd.RawOutputStream(
            samplerate=24000, channels=1, dtype="int16",
            blocksize=1200, callback=play,

        ):
            print("connected start speaking, ctrl+c to stop")

            tasks = [
                asyncio.create_task(send_audio()),
                asyncio.create_task(receive_audio()),
            ]

            try:
                done, _ = await asyncio.wait(
                    tasks, return_when=asyncio.FIRST_COMPLETED
                )

                for task in done:
                    task.result()

            finally:
                for task in tasks:
                    task.cancel()

                await asyncio.gather(*tasks, return_exceptions=True)
                await session.complete()
                
                
if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        pass
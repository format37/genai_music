#!/usr/bin/env python3
"""
Instant Music Generator - Generate and play music immediately!
Usage: python musigen_instant.py "smooth jazz" 15
"""

import asyncio
import sys
import tempfile
import wave
import subprocess
import os
from google import genai

# Read API key from key.txt
with open('key.txt', 'r') as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key, http_options={'api_version': 'v1alpha'})

async def instant_music(prompt, duration=10):
    """Generate music and play it instantly"""
    print(f"🎵 Generating '{prompt}' for {duration} seconds...")
    
    audio_chunks = []
    
    try:
        async with client.aio.live.music.connect(model='models/lyria-realtime-exp') as session:
            await session.set_weighted_prompts([
                {"text": prompt, "weight": 1.0}
            ])
            await session.set_music_generation_config({
                "bpm": 120,
                "temperature": 1.0
            })
            await session.play()
            
            import time
            start_time = time.time()
            
            async for message in session.receive():
                if message.server_content and message.server_content.audio_chunks:
                    for audio_chunk in message.server_content.audio_chunks:
                        audio_chunks.append(audio_chunk.data)
                        print("♪", end="", flush=True)
                
                if time.time() - start_time >= duration:
                    break
            
            await session.stop()
            print(f"\n🎶 Generated {len(audio_chunks)} chunks!")
        
        # Create temporary WAV file
        with tempfile.NamedTemporaryFile(suffix='.wav', delete=False) as temp_file:
            temp_path = temp_file.name
        
        # Write audio to WAV file
        with wave.open(temp_path, 'wb') as wav_file:
            wav_file.setnchannels(2)
            wav_file.setsampwidth(2)
            wav_file.setframerate(48000)
            
            for chunk in audio_chunks:
                wav_file.writeframes(chunk)
        
        print(f"🔊 Playing music...")
        
        # Try different audio players
        audio_players = [
            ['paplay'],  # PulseAudio
            ['aplay'],   # ALSA
            ['ffplay', '-nodisp', '-autoexit'],  # FFmpeg
            ['mpg123'],  # mpg123
            ['play']     # Sox
        ]
        
        played = False
        for player in audio_players:
            try:
                subprocess.run(player + [temp_path], check=True, 
                             stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                played = True
                break
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        
        if not played:
            print(f"❌ No audio player found. Music saved to: {temp_path}")
        else:
            print("🎉 Playback completed!")
            os.unlink(temp_path)
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("Usage: python musigen_instant.py \"prompt\" [duration]")
        print("Examples:")
        print("  python musigen_instant.py \"smooth jazz\"")
        print("  python musigen_instant.py \"upbeat electronic\" 20")
        return
    
    prompt = sys.argv[1]
    duration = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    
    print("🎵 Instant Music Generator")
    print(f"Prompt: {prompt}")
    print(f"Duration: {duration}s")
    print("-" * 30)
    
    try:
        asyncio.run(instant_music(prompt, duration))
    except KeyboardInterrupt:
        print("\n🛑 Stopped by user")

if __name__ == "__main__":
    main()
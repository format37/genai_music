import asyncio
import os
import argparse
import wave
import time
from google import genai

# Read API key from key.txt
with open('key.txt', 'r') as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key, http_options={'api_version': 'v1alpha'})

async def generate_music(prompt="minimal techno", bpm=120, temperature=1.0, duration=30, output_file="generated_music.wav"):
    """Generate music using Gemini API and save to file"""
    print(f"Generating music: '{prompt}' at {bpm} BPM for {duration} seconds...")
    
    audio_chunks = []
    start_time = time.time()
    
    try:
        async with client.aio.live.music.connect(model='models/lyria-realtime-exp') as session:
            await session.set_weighted_prompts([
                {"text": prompt, "weight": 1.0}
            ])
            await session.set_music_generation_config({
                "bpm": bpm,
                "temperature": temperature
            })
            await session.play()
            
            print("Streaming audio...")
            async for message in session.receive():
                if message.server_content and message.server_content.audio_chunks:
                    for audio_chunk in message.server_content.audio_chunks:
                        audio_chunks.append(audio_chunk.data)
                        print(f"Received audio chunk ({len(audio_chunks)} chunks so far, {len(audio_chunk.data)} bytes)")
                
                # Stop after specified duration
                if time.time() - start_time >= duration:
                    print(f"Reached {duration} second limit, stopping...")
                    break
            
            await session.stop()
            
    except Exception as e:
        print(f"Error during music generation: {e}")
        return False
    
    # Save audio chunks to WAV file
    if audio_chunks:
        try:
            with wave.open(output_file, 'wb') as wav_file:
                wav_file.setnchannels(2)  # Stereo (from audio/l16 format)
                wav_file.setsampwidth(2)  # 16-bit (from audio/l16 format)
                wav_file.setframerate(48000)  # 48 kHz (from audio/l16 format)
                
                for chunk in audio_chunks:
                    wav_file.writeframes(chunk)
            
            print(f"Music saved to: {output_file}")
            print(f"Generated {len(audio_chunks)} audio chunks ({duration} seconds)")
            return True
            
        except Exception as e:
            print(f"Error saving audio file: {e}")
            return False
    else:
        print("No audio chunks received")
        return False

def main():
    parser = argparse.ArgumentParser(description='Generate infinite music using Gemini API')
    parser.add_argument('--prompt', '-p', default='minimal techno', 
                       help='Music style prompt (default: minimal techno)')
    parser.add_argument('--bpm', '-b', type=int, default=120, 
                       help='Beats per minute (default: 120)')
    parser.add_argument('--temperature', '-t', type=float, default=1.0, 
                       help='Creativity temperature (default: 1.0)')
    parser.add_argument('--duration', '-d', type=int, default=30, 
                       help='Duration in seconds (default: 30)')
    parser.add_argument('--output', '-o', default='generated_music.wav', 
                       help='Output filename (default: generated_music.wav)')
    
    args = parser.parse_args()
    
    print("🎵 Gemini Music Generator")
    print(f"Prompt: {args.prompt}")
    print(f"BPM: {args.bpm}")
    print(f"Temperature: {args.temperature}")
    print(f"Duration: {args.duration}s")
    print(f"Output: {args.output}")
    print("-" * 40)
    
    try:
        success = asyncio.run(generate_music(
            prompt=args.prompt,
            bpm=args.bpm,
            temperature=args.temperature,
            duration=args.duration,
            output_file=args.output
        ))
        
        if success:
            print("✅ Music generation completed successfully!")
        else:
            print("❌ Music generation failed")
            
    except KeyboardInterrupt:
        print("\n🛑 Generation stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()

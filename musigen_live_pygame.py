import asyncio
import os
import argparse
import wave
import time
import threading
import queue
import tempfile
import pygame
from google import genai

# Read API key from key.txt
with open('key.txt', 'r') as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key, http_options={'api_version': 'v1alpha'})

class AudioStreamer:
    def __init__(self):
        # Initialize pygame mixer
        pygame.mixer.pre_init(frequency=48000, size=-16, channels=2, buffer=1024)
        pygame.mixer.init()
        
        self.audio_queue = queue.Queue()
        self.playing = False
        self.temp_files = []
        
    def create_temp_wav(self, audio_data):
        """Create a temporary WAV file from audio data"""
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        self.temp_files.append(temp_file.name)
        
        with wave.open(temp_file.name, 'wb') as wav_file:
            wav_file.setnchannels(2)  # Stereo
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(48000)  # 48 kHz
            wav_file.writeframes(audio_data)
        
        return temp_file.name
    
    def play_audio_chunk(self, audio_data):
        """Play audio chunk immediately"""
        try:
            # Create temporary WAV file
            temp_wav = self.create_temp_wav(audio_data)
            
            # Load and play the sound
            sound = pygame.mixer.Sound(temp_wav)
            sound.play()
            
            # Don't remove file immediately, let it play
            return sound
            
        except Exception as e:
            print(f"Error playing audio chunk: {e}")
            return None
    
    def cleanup(self):
        """Clean up temporary files"""
        pygame.mixer.quit()
        for temp_file in self.temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass

async def generate_and_play_music_pygame(prompt="minimal techno", bpm=120, temperature=1.0, duration=30, save_to_file=None):
    """Generate music and play it in real-time using pygame"""
    print(f"🎵 Generating and playing: '{prompt}' at {bpm} BPM for {duration} seconds...")
    
    # Initialize audio streamer
    streamer = AudioStreamer()
    audio_chunks_for_file = [] if save_to_file else None
    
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
            
            print("🎶 Streaming audio to speakers...")
            chunk_count = 0
            sounds = []
            
            async for message in session.receive():
                if message.server_content and message.server_content.audio_chunks:
                    for audio_chunk in message.server_content.audio_chunks:
                        chunk_count += 1
                        print(f"♪ Playing chunk {chunk_count} ({len(audio_chunk.data)} bytes)")
                        
                        # Play audio chunk immediately
                        sound = streamer.play_audio_chunk(audio_chunk.data)
                        if sound:
                            sounds.append(sound)
                        
                        # Also save for file if requested
                        if audio_chunks_for_file is not None:
                            audio_chunks_for_file.append(audio_chunk.data)
                
                # Stop after specified duration
                if time.time() - start_time >= duration:
                    print(f"⏰ Reached {duration} second limit, stopping...")
                    break
            
            await session.stop()
            
        # Wait for all sounds to finish playing
        print("🎵 Finishing playback...")
        # Give some time for the last chunks to play
        await asyncio.sleep(3)
        
        # Save to file if requested
        if save_to_file and audio_chunks_for_file:
            print(f"💾 Saving to {save_to_file}...")
            try:
                with wave.open(save_to_file, 'wb') as wav_file:
                    wav_file.setnchannels(2)  # Stereo
                    wav_file.setsampwidth(2)  # 16-bit
                    wav_file.setframerate(48000)  # 48 kHz
                    
                    for chunk in audio_chunks_for_file:
                        wav_file.writeframes(chunk)
                
                print(f"✅ Music saved to: {save_to_file}")
            except Exception as e:
                print(f"❌ Error saving file: {e}")
        
        print(f"🎉 Generated and played {chunk_count} audio chunks!")
        
        # Cleanup
        streamer.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Error during music generation: {e}")
        streamer.cleanup()
        return False

# Simpler approach: collect chunks and play continuously
async def generate_and_play_music_simple(prompt="minimal techno", bpm=120, temperature=1.0, duration=30, save_to_file=None):
    """Generate music, collect chunks, and play as a continuous stream"""
    print(f"🎵 Generating music: '{prompt}' at {bpm} BPM for {duration} seconds...")
    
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
            
            print("🎶 Collecting audio chunks...")
            chunk_count = 0
            
            async for message in session.receive():
                if message.server_content and message.server_content.audio_chunks:
                    for audio_chunk in message.server_content.audio_chunks:
                        chunk_count += 1
                        print(f"📦 Collected chunk {chunk_count} ({len(audio_chunk.data)} bytes)")
                        audio_chunks.append(audio_chunk.data)
                
                # Stop after specified duration
                if time.time() - start_time >= duration:
                    print(f"⏰ Reached {duration} second limit, stopping...")
                    break
            
            await session.stop()
        
        if audio_chunks:
            # Create a temporary WAV file with all chunks
            temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
            
            print(f"🎵 Creating playback file with {len(audio_chunks)} chunks...")
            with wave.open(temp_file.name, 'wb') as wav_file:
                wav_file.setnchannels(2)  # Stereo
                wav_file.setsampwidth(2)  # 16-bit
                wav_file.setframerate(48000)  # 48 kHz
                
                for chunk in audio_chunks:
                    wav_file.writeframes(chunk)
            
            # Initialize pygame and play
            pygame.mixer.init(frequency=48000, size=-16, channels=2)
            print("🔊 Playing generated music...")
            
            try:
                pygame.mixer.music.load(temp_file.name)
                pygame.mixer.music.play()
                
                # Wait for playback to finish
                while pygame.mixer.music.get_busy():
                    await asyncio.sleep(0.1)
                
                print("🎉 Playback completed!")
                
            except Exception as e:
                print(f"❌ Error during playback: {e}")
            
            finally:
                pygame.mixer.quit()
                os.unlink(temp_file.name)
            
            # Save to file if requested
            if save_to_file:
                print(f"💾 Saving to {save_to_file}...")
                try:
                    with wave.open(save_to_file, 'wb') as wav_file:
                        wav_file.setnchannels(2)  # Stereo
                        wav_file.setsampwidth(2)  # 16-bit
                        wav_file.setframerate(48000)  # 48 kHz
                        
                        for chunk in audio_chunks:
                            wav_file.writeframes(chunk)
                    
                    print(f"✅ Music saved to: {save_to_file}")
                except Exception as e:
                    print(f"❌ Error saving file: {e}")
            
            return True
        else:
            print("❌ No audio chunks received")
            return False
        
    except Exception as e:
        print(f"❌ Error during music generation: {e}")
        return False

def main():
    parser = argparse.ArgumentParser(description='Generate and play infinite music using Gemini API')
    parser.add_argument('--prompt', '-p', default='minimal techno', 
                       help='Music style prompt (default: minimal techno)')
    parser.add_argument('--bpm', '-b', type=int, default=120, 
                       help='Beats per minute (default: 120)')
    parser.add_argument('--temperature', '-t', type=float, default=1.0, 
                       help='Creativity temperature (default: 1.0)')
    parser.add_argument('--duration', '-d', type=int, default=30, 
                       help='Duration in seconds (default: 30)')
    parser.add_argument('--save', '-s', 
                       help='Also save to WAV file (optional)')
    parser.add_argument('--realtime', '-r', action='store_true',
                       help='Try real-time chunk playback (experimental)')
    
    args = parser.parse_args()
    
    print("🎵 Gemini Live Music Generator")
    print(f"Prompt: {args.prompt}")
    print(f"BPM: {args.bpm}")
    print(f"Temperature: {args.temperature}")
    print(f"Duration: {args.duration}s")
    if args.save:
        print(f"Save to: {args.save}")
    print(f"Mode: {'Real-time' if args.realtime else 'Buffered'}")
    print("-" * 40)
    
    try:
        if args.realtime:
            success = asyncio.run(generate_and_play_music_pygame(
                prompt=args.prompt,
                bpm=args.bpm,
                temperature=args.temperature,
                duration=args.duration,
                save_to_file=args.save
            ))
        else:
            success = asyncio.run(generate_and_play_music_simple(
                prompt=args.prompt,
                bpm=args.bpm,
                temperature=args.temperature,
                duration=args.duration,
                save_to_file=args.save
            ))
        
        if success:
            print("✅ Music generation and playback completed successfully!")
        else:
            print("❌ Music generation failed")
            
    except KeyboardInterrupt:
        print("\n🛑 Playback stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
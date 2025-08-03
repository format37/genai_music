#!/usr/bin/env python3
"""
Endless Music Generator - Simple infinite music streams

Usage:
  python musigen_endless.py "ambient"           # Run forever
  python musigen_endless.py "jazz" --minutes 30 # Run for 30 minutes
  python musigen_endless.py "electronic" -m 60  # Run for 1 hour
"""

import asyncio
import argparse
import signal
import time
import threading
import queue
import tempfile
import pygame
import wave
from google import genai

# Read API key from key.txt
with open('key.txt', 'r') as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key, http_options={'api_version': 'v1alpha'})

class EndlessPlayer:
    def __init__(self):
        pygame.mixer.pre_init(frequency=48000, size=-16, channels=2, buffer=1024)
        pygame.mixer.init()
        pygame.mixer.set_num_channels(4)
        
        self.audio_queue = queue.Queue(maxsize=8)
        self.running = False
        self.temp_files = []
        self.total_time = 0
        self.chunks_played = 0
        
    def create_temp_wav(self, audio_data):
        """Create temporary WAV file"""
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        self.temp_files.append(temp_file.name)
        
        with wave.open(temp_file.name, 'wb') as wav_file:
            wav_file.setnchannels(2)
            wav_file.setsampwidth(2) 
            wav_file.setframerate(48000)
            wav_file.writeframes(audio_data)
        
        return temp_file.name
    
    def playback_worker(self):
        """Continuous playback thread"""
        print("🎧 Endless playback started")
        channel_index = 0
        
        while self.running:
            try:
                audio_data = self.audio_queue.get(timeout=2.0)
                
                if audio_data is None:  # Stop signal
                    break
                
                temp_wav = self.create_temp_wav(audio_data)
                sound = pygame.mixer.Sound(temp_wav)
                
                channel = pygame.mixer.Channel(channel_index)
                channel_index = (channel_index + 1) % 4
                
                channel.play(sound)
                self.chunks_played += 1
                
                # Calculate timing for seamless playback
                chunk_duration = len(audio_data) / (48000 * 2 * 2)
                self.total_time += chunk_duration
                
                minutes = int(self.total_time // 60)
                seconds = int(self.total_time % 60)
                
                print(f"🎵 Playing... {minutes:02d}:{seconds:02d} ({self.chunks_played} chunks, queue: {self.audio_queue.qsize()})")
                
                # Overlap for seamless playback
                overlap = 0.1
                wait_time = max(0.01, chunk_duration - overlap)
                time.sleep(wait_time)
                
            except queue.Empty:
                print("⏳ Waiting for audio...")
                continue
            except Exception as e:
                print(f"❌ Playback error: {e}")
                continue
    
    def add_chunk(self, audio_data):
        """Add audio chunk to queue"""
        try:
            self.audio_queue.put(audio_data, block=False)
            return True
        except queue.Full:
            print("⚠️ Audio buffer full")
            return False
    
    def start(self):
        """Start playback"""
        self.running = True
        self.playback_thread = threading.Thread(target=self.playback_worker, daemon=True)
        self.playback_thread.start()
    
    def stop(self):
        """Stop playback"""
        self.running = False
        self.audio_queue.put(None)  # Stop signal
        
        if hasattr(self, 'playback_thread'):
            self.playback_thread.join(timeout=2)
    
    def cleanup(self):
        """Clean up resources"""
        self.stop()
        pygame.mixer.quit()
        
        # Clean up temp files
        for temp_file in self.temp_files:
            try:
                import os
                os.unlink(temp_file)
            except:
                pass

class EndlessMusicGenerator:
    def __init__(self, prompt, bpm=120):
        self.prompt = prompt
        self.bpm = bpm
        self.player = EndlessPlayer()
        self.running = False
        self.start_time = None
        
        # Set up graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        
    def signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        print(f"\n🛑 Stopping endless generation...")
        self.stop()
    
    async def generate_endless_session(self):
        """Generate one endless session"""
        session_chunks = 0
        
        try:
            async with client.aio.live.music.connect(model='models/lyria-realtime-exp') as session:
                await session.set_weighted_prompts([
                    {"text": self.prompt, "weight": 1.0}
                ])
                await session.set_music_generation_config({
                    "bpm": self.bpm,
                    "temperature": 1.0
                })
                await session.play()
                
                async for message in session.receive():
                    if not self.running:
                        break
                    
                    if message.server_content and message.server_content.audio_chunks:
                        for audio_chunk in message.server_content.audio_chunks:
                            if self.player.add_chunk(audio_chunk.data):
                                session_chunks += 1
                            
                            if not self.running:
                                break
                
                await session.stop()
                
        except Exception as e:
            print(f"❌ Session error: {e}")
        
        return session_chunks
    
    async def run_endless(self, max_minutes=None):
        """Run endless generation"""
        self.running = True
        self.start_time = time.time()
        
        # Start playback
        self.player.start()
        
        print(f"🚀 Starting endless generation: '{self.prompt}'")
        if max_minutes:
            print(f"⏰ Will run for {max_minutes} minutes")
        else:
            print("♾️  Will run forever (press Ctrl+C to stop)")
        print("-" * 50)
        
        session_count = 0
        total_chunks = 0
        
        while self.running:
            # Check time limit
            if max_minutes:
                elapsed_minutes = (time.time() - self.start_time) / 60
                if elapsed_minutes >= max_minutes:
                    print(f"⏰ Reached {max_minutes} minute limit")
                    break
            
            session_count += 1
            print(f"🔄 Starting session #{session_count}...")
            
            # Generate session
            chunks = await self.generate_endless_session()
            total_chunks += chunks
            
            if chunks == 0:
                print("⚠️ No chunks generated, retrying...")
                await asyncio.sleep(2)
            
            if self.running:
                print(f"✅ Session #{session_count} complete ({chunks} chunks)")
                await asyncio.sleep(0.5)  # Brief pause between sessions
        
        # Stop gracefully
        print(f"🎉 Endless generation finished!")
        print(f"📊 Total: {session_count} sessions, {total_chunks} chunks")
        
        elapsed = time.time() - self.start_time
        print(f"⏰ Ran for {elapsed/60:.1f} minutes")
    
    def stop(self):
        """Stop endless generation"""
        self.running = False
        self.player.stop()
    
    def cleanup(self):
        """Clean up resources"""
        self.stop()
        self.player.cleanup()

async def main():
    parser = argparse.ArgumentParser(description='Generate endless AI music')
    parser.add_argument('prompt', help='Music style prompt (e.g., "ambient", "jazz", "electronic")')
    parser.add_argument('--bpm', '-b', type=int, default=120, help='BPM (default: 120)')
    parser.add_argument('--minutes', '-m', type=int, help='Run for X minutes (default: infinite)')
    
    args = parser.parse_args()
    
    print("🎵 Endless Music Generator")
    print(f"Prompt: {args.prompt}")
    print(f"BPM: {args.bpm}")
    print(f"Duration: {'♾️  Infinite' if not args.minutes else f'{args.minutes} minutes'}")
    print("-" * 40)
    
    generator = EndlessMusicGenerator(args.prompt, args.bpm)
    
    try:
        await generator.run_endless(args.minutes)
    except Exception as e:
        print(f"❌ Error: {e}")
    finally:
        generator.cleanup()

if __name__ == "__main__":
    asyncio.run(main())
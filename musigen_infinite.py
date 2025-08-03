#!/usr/bin/env python3
"""
Infinite Music Generator - Generate endless AI music streams!

Features:
- Truly infinite generation (runs forever until stopped)
- Session management with automatic reconnection
- Dynamic prompt changing during playback
- Graceful interruption handling
- Multiple infinity modes
"""

import asyncio
import os
import argparse
import signal
import time
import threading
import queue
import tempfile
import pygame
import random
from google import genai

# Read API key from key.txt
with open('key.txt', 'r') as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key, http_options={'api_version': 'v1alpha'})

class InfiniteAudioStreamer:
    def __init__(self, min_buffer_chunks=3, max_buffer_chunks=10):
        # Initialize pygame mixer
        pygame.mixer.pre_init(frequency=48000, size=-16, channels=2, buffer=1024)
        pygame.mixer.init()
        pygame.mixer.set_num_channels(6)  # More channels for smoother infinite playback
        
        self.min_buffer_chunks = min_buffer_chunks
        self.max_buffer_chunks = max_buffer_chunks
        self.chunk_queue = queue.Queue(maxsize=max_buffer_chunks)
        self.playback_active = False
        self.should_stop = False
        self.temp_files = []
        self.playback_thread = None
        self.total_chunks_played = 0
        self.session_count = 0
        
        print(f"🎵 Initialized infinite audio streamer (buffer: {min_buffer_chunks}-{max_buffer_chunks} chunks)")
    
    def add_chunk(self, audio_data):
        """Add audio chunk to buffer (non-blocking)"""
        try:
            self.chunk_queue.put(audio_data, block=False)
            return True
        except queue.Full:
            print("⚠️ Buffer full, dropping chunk")
            return False
    
    def get_buffer_status(self):
        """Get current buffer status"""
        return self.chunk_queue.qsize()
    
    def create_temp_wav(self, audio_data):
        """Create a temporary WAV file from audio data"""
        temp_file = tempfile.NamedTemporaryFile(suffix='.wav', delete=False)
        self.temp_files.append(temp_file.name)
        
        import wave
        with wave.open(temp_file.name, 'wb') as wav_file:
            wav_file.setnchannels(2)
            wav_file.setsampwidth(2)
            wav_file.setframerate(48000)
            wav_file.writeframes(audio_data)
        
        return temp_file.name
    
    def infinite_playback_worker(self):
        """Background thread for infinite continuous playback"""
        print("🎧 Infinite playback worker started")
        
        # Wait for initial buffer
        while self.get_buffer_status() < self.min_buffer_chunks and not self.should_stop:
            print(f"📦 Initial buffering... ({self.get_buffer_status()}/{self.min_buffer_chunks} chunks)")
            time.sleep(0.5)
        
        if self.should_stop:
            return
        
        print(f"🔊 Starting infinite playback with {self.get_buffer_status()} chunks in buffer")
        
        channel_index = 0
        
        while not self.should_stop:
            try:
                # Get next chunk with timeout
                audio_data = self.chunk_queue.get(timeout=1.0)
                
                # Create and play chunk
                temp_wav = self.create_temp_wav(audio_data)
                
                try:
                    sound = pygame.mixer.Sound(temp_wav)
                    channel = pygame.mixer.Channel(channel_index)
                    channel_index = (channel_index + 1) % 6  # Cycle through 6 channels
                    
                    channel.play(sound)
                    self.total_chunks_played += 1
                    
                    # Calculate timing
                    chunk_duration = len(audio_data) / (48000 * 2 * 2)
                    
                    print(f"🎵 Playing chunk #{self.total_chunks_played} (buffer: {self.get_buffer_status()}, session: {self.session_count})")
                    
                    # Smart overlap for seamless playback
                    overlap_time = 0.08  # 80ms overlap
                    wait_time = max(0.01, chunk_duration - overlap_time)
                    time.sleep(wait_time)
                    
                except Exception as e:
                    print(f"❌ Error playing chunk: {e}")
                
            except queue.Empty:
                if not self.should_stop:
                    print("⏳ Waiting for more chunks (infinite mode)...")
                continue
            except Exception as e:
                print(f"❌ Playback error: {e}")
                if not self.should_stop:
                    time.sleep(0.1)  # Brief pause before continuing
                continue
        
        print(f"🎉 Infinite playback worker stopped (played {self.total_chunks_played} total chunks)")
    
    def start_playback(self):
        """Start the infinite playback thread"""
        self.playback_active = True
        self.playback_thread = threading.Thread(target=self.infinite_playback_worker, daemon=True)
        self.playback_thread.start()
    
    def stop_playback(self):
        """Stop infinite playback gracefully"""
        print("🛑 Stopping infinite playback...")
        self.should_stop = True
        
        if self.playback_thread:
            self.playback_thread.join(timeout=3.0)
    
    def increment_session(self):
        """Increment session counter"""
        self.session_count += 1
    
    def cleanup(self):
        """Clean up resources"""
        self.stop_playback()
        pygame.mixer.quit()
        
        # Clean up temp files (keep recent ones for ongoing playback)
        files_to_remove = self.temp_files[:-10]  # Keep last 10 files
        for temp_file in files_to_remove:
            try:
                os.unlink(temp_file)
            except:
                pass
        self.temp_files = self.temp_files[-10:]

class InfiniteMusicGenerator:
    def __init__(self, base_prompt, bpm=120, temperature=1.0, mode="continuous"):
        self.base_prompt = base_prompt
        self.bpm = bpm
        self.temperature = temperature
        self.mode = mode
        self.streamer = InfiniteAudioStreamer()
        self.running = False
        self.prompt_queue = queue.Queue()
        self.prompt_queue.put(base_prompt)  # Start with base prompt
        
        # Set up signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
    
    def signal_handler(self, signum, frame):
        """Handle graceful shutdown"""
        print(f"\n🛑 Received signal {signum}, shutting down gracefully...")
        self.stop()
    
    def add_prompt(self, new_prompt):
        """Add a new prompt to the queue for dynamic changing"""
        try:
            self.prompt_queue.put(new_prompt, block=False)
            print(f"📝 Added new prompt to queue: '{new_prompt}'")
        except queue.Full:
            print("⚠️ Prompt queue full, ignoring new prompt")
    
    def get_next_prompt(self):
        """Get next prompt from queue or generate variation"""
        try:
            # Try to get user-defined prompt first
            return self.prompt_queue.get_nowait()
        except queue.Empty:
            # Generate variation of base prompt
            return self.generate_prompt_variation()
    
    def generate_prompt_variation(self):
        """Generate creative variations of the base prompt"""
        if self.mode == "evolving":
            variations = [
                f"{self.base_prompt} with more energy",
                f"{self.base_prompt} with ambient textures",
                f"{self.base_prompt} with deeper bass",
                f"{self.base_prompt} with ethereal atmosphere",
                f"{self.base_prompt} with rhythmic variations",
                f"melodic {self.base_prompt}",
                f"atmospheric {self.base_prompt}",
                f"minimal {self.base_prompt}",
                f"{self.base_prompt} with subtle changes"
            ]
            return random.choice(variations)
        else:
            return self.base_prompt
    
    async def generate_session(self, session_duration=60):
        """Generate one session of music"""
        current_prompt = self.get_next_prompt()
        print(f"🎶 Starting session #{self.streamer.session_count + 1} with: '{current_prompt}'")
        
        try:
            async with client.aio.live.music.connect(model='models/lyria-realtime-exp') as session:
                await session.set_weighted_prompts([
                    {"text": current_prompt, "weight": 1.0}
                ])
                await session.set_music_generation_config({
                    "bpm": self.bpm,
                    "temperature": self.temperature
                })
                await session.play()
                
                self.streamer.increment_session()
                start_time = time.time()
                chunk_count = 0
                
                async for message in session.receive():
                    if not self.running:
                        break
                        
                    if message.server_content and message.server_content.audio_chunks:
                        for audio_chunk in message.server_content.audio_chunks:
                            chunk_count += 1
                            self.streamer.add_chunk(audio_chunk.data)
                    
                    # End session after specified duration
                    if time.time() - start_time >= session_duration:
                        print(f"⏰ Session complete ({chunk_count} chunks generated)")
                        break
                
                await session.stop()
                return True
                
        except Exception as e:
            print(f"❌ Session error: {e}")
            return False
    
    async def run_infinite(self, session_duration=60, max_sessions=None):
        """Run infinite music generation"""
        print(f"🚀 Starting infinite music generation...")
        print(f"📊 Mode: {self.mode}")
        print(f"⏱️  Session duration: {session_duration}s")
        print(f"🔄 Max sessions: {'∞' if max_sessions is None else max_sessions}")
        print(f"🎵 Base prompt: '{self.base_prompt}'")
        print("-" * 50)
        
        self.running = True
        
        # Start playback
        self.streamer.start_playback()
        
        session_count = 0
        
        while self.running:
            if max_sessions and session_count >= max_sessions:
                print(f"✅ Reached maximum sessions ({max_sessions})")
                break
            
            # Generate one session
            success = await self.generate_session(session_duration)
            session_count += 1
            
            if not success:
                print("⚠️ Session failed, retrying in 2 seconds...")
                await asyncio.sleep(2)
                continue
            
            if self.running:
                print(f"🔄 Preparing next session... (completed: {session_count})")
                await asyncio.sleep(1)  # Brief pause between sessions
        
        print(f"🎉 Infinite generation completed! Generated {session_count} sessions")
    
    def stop(self):
        """Stop infinite generation"""
        self.running = False
        self.streamer.stop_playback()
    
    def cleanup(self):
        """Clean up resources"""
        self.stop()
        self.streamer.cleanup()

async def main():
    parser = argparse.ArgumentParser(description='Generate infinite AI music streams')
    parser.add_argument('--prompt', '-p', default='minimal techno', 
                       help='Base music prompt (default: minimal techno)')
    parser.add_argument('--bpm', '-b', type=int, default=120, 
                       help='Beats per minute (default: 120)')
    parser.add_argument('--temperature', '-t', type=float, default=1.0, 
                       help='Creativity temperature (default: 1.0)')
    parser.add_argument('--session-duration', '-s', type=int, default=60, 
                       help='Duration of each generation session in seconds (default: 60)')
    parser.add_argument('--max-sessions', '-m', type=int, 
                       help='Maximum number of sessions (default: infinite)')
    parser.add_argument('--mode', choices=['continuous', 'evolving'], default='continuous',
                       help='Generation mode: continuous (same prompt) or evolving (variations)')
    
    args = parser.parse_args()
    
    print("🎵 Gemini Infinite Music Generator")
    print(f"Prompt: {args.prompt}")
    print(f"BPM: {args.bpm}")
    print(f"Temperature: {args.temperature}")
    print(f"Mode: {args.mode}")
    print(f"Session duration: {args.session_duration}s")
    print(f"Max sessions: {'∞' if args.max_sessions is None else args.max_sessions}")
    print("-" * 40)
    print("Press Ctrl+C to stop gracefully")
    print("-" * 40)
    
    generator = InfiniteMusicGenerator(
        base_prompt=args.prompt,
        bpm=args.bpm,
        temperature=args.temperature,
        mode=args.mode
    )
    
    try:
        await generator.run_infinite(
            session_duration=args.session_duration,
            max_sessions=args.max_sessions
        )
    except KeyboardInterrupt:
        print("\n🛑 Interrupted by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
    finally:
        generator.cleanup()
        print("✅ Cleanup completed")

if __name__ == "__main__":
    print("🎵 Starting Infinite Music Generator...")
    asyncio.run(main())
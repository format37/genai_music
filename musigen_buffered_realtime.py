import asyncio
import os
import argparse
import wave
import time
import threading
import queue
import tempfile
import pygame
import numpy as np
from google import genai

# Read API key from key.txt
with open('key.txt', 'r') as f:
    api_key = f.read().strip()

client = genai.Client(api_key=api_key, http_options={'api_version': 'v1alpha'})

class BufferedRealTimePlayer:
    def __init__(self, min_buffer_chunks=3, max_buffer_chunks=10):
        # Initialize pygame mixer
        pygame.mixer.pre_init(frequency=48000, size=-16, channels=2, buffer=2048)
        pygame.mixer.init()
        
        self.min_buffer_chunks = min_buffer_chunks
        self.max_buffer_chunks = max_buffer_chunks
        self.chunk_queue = queue.Queue(maxsize=max_buffer_chunks)
        self.playback_active = False
        self.generation_complete = False
        self.temp_files = []
        self.playback_thread = None
        
        print(f"🎵 Initialized buffered player (min: {min_buffer_chunks}, max: {max_buffer_chunks} chunks)")
    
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
        
        with wave.open(temp_file.name, 'wb') as wav_file:
            wav_file.setnchannels(2)  # Stereo
            wav_file.setsampwidth(2)  # 16-bit
            wav_file.setframerate(48000)  # 48 kHz
            wav_file.writeframes(audio_data)
        
        return temp_file.name
    
    def playback_worker(self):
        """Background thread for continuous playback"""
        print("🎧 Playback worker started")
        
        # Wait for minimum buffer before starting
        while self.get_buffer_status() < self.min_buffer_chunks and not self.generation_complete:
            print(f"📦 Buffering... ({self.get_buffer_status()}/{self.min_buffer_chunks} chunks)")
            time.sleep(0.5)
        
        if self.get_buffer_status() == 0 and self.generation_complete:
            print("❌ No chunks to play")
            return
        
        print(f"🔊 Starting playback with {self.get_buffer_status()} chunks in buffer")
        
        while True:
            try:
                # Get next chunk (with timeout)
                audio_data = self.chunk_queue.get(timeout=2.0)
                
                # Create and play chunk
                temp_wav = self.create_temp_wav(audio_data)
                
                try:
                    sound = pygame.mixer.Sound(temp_wav)
                    channel = sound.play()
                    
                    # Calculate chunk duration (assuming 48kHz, 16-bit, stereo)
                    chunk_duration = len(audio_data) / (48000 * 2 * 2)  # bytes / (sample_rate * channels * bytes_per_sample)
                    
                    print(f"♪ Playing chunk ({self.get_buffer_status()} chunks remaining, {chunk_duration:.1f}s)")
                    
                    # Wait for chunk to almost finish before playing next
                    # Use smaller overlap for smoother transitions
                    overlap_time = 0.1  # 100ms overlap for smoother transition
                    wait_time = max(0, chunk_duration - overlap_time)
                    time.sleep(wait_time)
                    
                except Exception as e:
                    print(f"❌ Error playing chunk: {e}")
                
            except queue.Empty:
                if self.generation_complete:
                    print("🎵 All chunks played, finishing...")
                    break
                else:
                    print("⏳ Waiting for more chunks...")
                    continue
            except Exception as e:
                print(f"❌ Playback error: {e}")
                break
        
        print("🎉 Playback worker finished")
    
    def start_playback(self):
        """Start the playback thread"""
        self.playback_active = True
        self.playback_thread = threading.Thread(target=self.playback_worker, daemon=True)
        self.playback_thread.start()
    
    def stop_generation(self):
        """Signal that chunk generation is complete"""
        self.generation_complete = True
    
    def wait_for_completion(self):
        """Wait for playback to complete"""
        if self.playback_thread:
            self.playback_thread.join()
    
    def cleanup(self):
        """Clean up resources"""
        pygame.mixer.quit()
        for temp_file in self.temp_files:
            try:
                os.unlink(temp_file)
            except:
                pass

async def generate_buffered_realtime_music(prompt="minimal techno", bpm=120, temperature=1.0, duration=30, save_to_file=None):
    """Generate music with buffered real-time playback"""
    print(f"🎵 Generating buffered real-time: '{prompt}' at {bpm} BPM for {duration} seconds...")
    
    # Initialize buffered player
    player = BufferedRealTimePlayer(min_buffer_chunks=2, max_buffer_chunks=8)
    audio_chunks_for_file = [] if save_to_file else None
    
    start_time = time.time()
    
    try:
        # Start playback thread
        player.start_playback()
        
        async with client.aio.live.music.connect(model='models/lyria-realtime-exp') as session:
            await session.set_weighted_prompts([
                {"text": prompt, "weight": 1.0}
            ])
            await session.set_music_generation_config({
                "bpm": bpm,
                "temperature": temperature
            })
            await session.play()
            
            print("🎶 Generating chunks in background...")
            chunk_count = 0
            
            async for message in session.receive():
                if message.server_content and message.server_content.audio_chunks:
                    for audio_chunk in message.server_content.audio_chunks:
                        chunk_count += 1
                        
                        # Add chunk to buffer
                        success = player.add_chunk(audio_chunk.data)
                        status = "✓" if success else "✗"
                        
                        print(f"📦 Generated chunk {chunk_count} {status} (buffer: {player.get_buffer_status()} chunks)")
                        
                        # Also save for file if requested
                        if audio_chunks_for_file is not None:
                            audio_chunks_for_file.append(audio_chunk.data)
                
                # Stop after specified duration
                if time.time() - start_time >= duration:
                    print(f"⏰ Reached {duration} second limit, stopping generation...")
                    break
            
            await session.stop()
        
        # Signal generation complete
        player.stop_generation()
        print(f"✅ Generation complete! Generated {chunk_count} chunks")
        
        # Wait for playback to finish
        print("🎵 Waiting for buffered playback to complete...")
        player.wait_for_completion()
        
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
        
        print(f"🎉 Buffered real-time playback completed!")
        
        # Cleanup
        player.cleanup()
        return True
        
    except Exception as e:
        print(f"❌ Error during music generation: {e}")
        player.cleanup()
        return False

def main():
    parser = argparse.ArgumentParser(description='Generate music with buffered real-time playback')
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
    parser.add_argument('--min-buffer', type=int, default=2,
                       help='Minimum chunks to buffer before playback (default: 2)')
    parser.add_argument('--max-buffer', type=int, default=8,
                       help='Maximum buffer size (default: 8)')
    
    args = parser.parse_args()
    
    print("🎵 Gemini Buffered Real-Time Music Generator")
    print(f"Prompt: {args.prompt}")
    print(f"BPM: {args.bpm}")
    print(f"Temperature: {args.temperature}")
    print(f"Duration: {args.duration}s")
    print(f"Buffer: {args.min_buffer}-{args.max_buffer} chunks")
    if args.save:
        print(f"Save to: {args.save}")
    print("-" * 40)
    
    try:
        success = asyncio.run(generate_buffered_realtime_music(
            prompt=args.prompt,
            bpm=args.bpm,
            temperature=args.temperature,
            duration=args.duration,
            save_to_file=args.save
        ))
        
        if success:
            print("✅ Buffered real-time generation completed successfully!")
        else:
            print("❌ Music generation failed")
            
    except KeyboardInterrupt:
        print("\n🛑 Playback stopped by user")
    except Exception as e:
        print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
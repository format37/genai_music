# 🎵 Gemini Music Generator

Generate infinite, AI-powered instrumental music using Google's Gemini API with Lyria RealTime model. Create music in any style, tempo, and mood with simple text prompts!

## ✨ Features

- 🎶 **Real-time music generation** using Google's experimental Lyria RealTime API
- 🎧 **Live playback** - hear music as it's being generated
- 💾 **File export** - save generated music as high-quality WAV files
- 🎛️ **Full control** - customize BPM, creativity, duration, and style
- 🎨 **Any genre** - from jazz to techno, ambient to rock
- ⚡ **Multiple modes** - instant, buffered, real-time streaming

## 📋 Requirements

- Python 3.7+
- Google Gemini API key
- Required packages: `google-genai`, `pygame`, `numpy`

## 🚀 Quick Start

1. **Install dependencies:**
```bash
pip install google-genai pygame numpy
```

2. **Get your Gemini API key:**
   - Visit [Google AI Studio](https://aistudio.google.com/app/apikey)
   - Create an API key
   - Save it to `key.txt` in the project directory

3. **Generate your first song:**
```bash
python musigen_instant.py "smooth jazz" 20
```

## 🎮 Available Scripts

### 1. 🚀 `musigen_instant.py` - Quick & Simple

**Perfect for:** Quick music generation with minimal setup

```bash
# Basic usage
python musigen_instant.py "PROMPT" [DURATION]

# Examples
python musigen_instant.py "smooth jazz"                    # 10 seconds (default)
python musigen_instant.py "ambient electronic" 30         # 30 seconds
python musigen_instant.py "bebop jazz improvisation" 45   # 45 seconds
```

### 3. 🔄 `musigen_buffered_realtime.py` - Advanced Buffered Real-Time

**Perfect for:** Customizable buffering and advanced real-time control

```bash
python musigen_buffered_realtime.py [OPTIONS]
```

**Features:**
- 📦 **Configurable buffering** - set min/max buffer sizes
- 🎛️ **Advanced controls** - fine-tune buffer behavior
- 📊 **Buffer monitoring** - see exactly what's happening
- ⚙️ **Debugging info** - detailed playback information

**Additional Options:**
- `--min-buffer`: Minimum chunks to buffer before playback (default: 2)
- `--max-buffer`: Maximum buffer size (default: 8)

**Examples:**
```bash
# Conservative buffering (more stable)
python musigen_buffered_realtime.py --prompt "jazz" --min-buffer 4 --max-buffer 10

# Aggressive buffering (lower latency)
python musigen_buffered_realtime.py --prompt "electronic" --min-buffer 1 --max-buffer 3

# Detailed monitoring
python musigen_buffered_realtime.py --prompt "ambient" --duration 30 --save ambient.wav
```

### 4. 🎛️ `musigen_live_pygame.py` - Basic Real-Time Player

**Perfect for:** Simple real-time playback experiments

```bash
python musigen_live_pygame.py [OPTIONS]
```

**Options:**
- `--prompt, -p`: Music style prompt (default: "minimal techno")
- `--duration, -d`: Duration in seconds (default: 30)
- `--bpm, -b`: Beats per minute (default: 120)
- `--temperature, -t`: Creativity level 0.1-2.0 (default: 1.0)
- `--save, -s`: Save to WAV file
- `--realtime, -r`: Real-time chunk playback (has gaps)

**Examples:**
```bash
# Buffered playback (smoother)
python musigen_live_pygame.py --prompt "smooth jazz" --duration 20

# Real-time streaming (experimental, with gaps)
python musigen_live_pygame.py --prompt "electronic dance" --duration 15 --realtime
```

### 5. ♾️ `musigen_endless.py` - Simple Infinite Generation (NEW!)

**Perfect for:** Endless music streams with simple controls

```bash
python musigen_endless.py "PROMPT" [OPTIONS]
```

**Features:**
- ♾️ **True infinity** - runs forever until stopped
- 🔄 **Auto-reconnection** - seamlessly handles API sessions
- ⏰ **Time control** - set duration limits or run forever
- 🎵 **Seamless playback** - no gaps between sessions

**Examples:**
```bash
# Run forever (press Ctrl+C to stop)
python musigen_endless.py "peaceful ambient"

# Run for specific time
python musigen_endless.py "electronic dance" --minutes 30
python musigen_endless.py "smooth jazz" -m 60

# Custom BPM
python musigen_endless.py "minimal techno" --bpm 140 --minutes 45
```

### 6. 🎛️ `musigen_infinite.py` - Advanced Infinite Generation

**Perfect for:** Complex infinite streams with evolution and control

```bash
python musigen_infinite.py [OPTIONS]
```

**Advanced Features:**
- 🧬 **Evolving mode** - automatically varies the prompt
- 🔄 **Session management** - configurable session durations
- 📊 **Detailed monitoring** - track sessions, chunks, and time
- 🛑 **Graceful shutdown** - handles interruptions cleanly

**Options:**
- `--mode`: `continuous` (same prompt) or `evolving` (variations)
- `--session-duration`: Length of each generation session (default: 60s)
- `--max-sessions`: Maximum sessions before stopping

**Examples:**
```bash
# Basic infinite generation
python musigen_infinite.py --prompt "ambient" 

# Evolving ambient music (auto-variations)
python musigen_infinite.py --prompt "ambient" --mode evolving

# Limited sessions with custom timing
python musigen_infinite.py --prompt "jazz" --session-duration 45 --max-sessions 10

# High-energy evolving electronic
python musigen_infinite.py --prompt "electronic" --bpm 140 --mode evolving
```

### 7. 🎛️ `musigen_infinite_control.py` - Live Control Interface

**Perfect for:** Changing music style while infinite generation runs

```bash
python musigen_infinite_control.py
```

**Interactive Commands:**
- `jazz` - Switch to jazz
- `electronic` - Switch to electronic  
- `p custom prompt` - Use custom prompt
- `status` - Show current status
- `help` - Show all commands

### 8. 💾 `musigen.py` - File Export Only

**Perfect for:** Creating music files without playback

```bash
python musigen.py [OPTIONS]
```

**Options:**
- `--prompt, -p`: Music style prompt (default: "minimal techno")
- `--duration, -d`: Duration in seconds (default: 30)
- `--bpm, -b`: Beats per minute (default: 120)
- `--temperature, -t`: Creativity level 0.1-2.0 (default: 1.0)
- `--output, -o`: Output filename (default: "generated_music.wav")

**Examples:**
```bash
# Basic file generation
python musigen.py --prompt "jazz fusion" --duration 60 --output jazz.wav

# High-tempo electronic
python musigen.py --prompt "hard techno" --bpm 150 --temperature 2.0 --duration 120 --output techno.wav
```

## 🎨 Music Style Examples

### 🎷 Jazz Styles
```bash
# Smooth jazz
python musigen_instant.py "smooth jazz with saxophone" 30

# Bebop improvisation
python musigen_live_pygame.py --prompt "bebop jazz piano improvisation" --bpm 140 --duration 25

# Jazz fusion
python musigen.py --prompt "jazz fusion with electric guitar" --duration 45 --output fusion.wav
```

### 🎛️ Electronic Music
```bash
# Minimal techno
python musigen_instant.py "minimal techno" 20

# Ambient electronic
python musigen_live_pygame.py --prompt "atmospheric ambient electronic" --bpm 90 --duration 40 --save ambient.wav

# Dance music
python musigen_live_pygame.py --prompt "high energy electronic dance music" --bpm 128 --duration 30 --realtime
```

### 🎸 Rock & Alternative
```bash
# Classic rock
python musigen_instant.py "classic rock guitar riffs" 35

# Post-rock
python musigen_live_pygame.py --prompt "atmospheric post-rock" --bpm 110 --duration 50

# Alternative rock
python musigen.py --prompt "alternative rock with driving bass" --bpm 120 --duration 60 --output rock.wav
```

### 🌙 Ambient & Chill
```bash
# Lo-fi hip hop
python musigen_instant.py "lo-fi hip hop for studying" 45

# Peaceful ambient
python musigen_live_pygame.py --prompt "peaceful ambient for meditation" --bpm 60 --temperature 0.8 --duration 60

# Nature sounds fusion
python musigen.py --prompt "ambient with nature sounds" --duration 120 --output nature.wav
```

### 🌍 World Music
```bash
# Latin jazz
python musigen_instant.py "latin jazz with congas" 25

# Celtic folk
python musigen_live_pygame.py --prompt "celtic folk with fiddle" --bpm 100 --duration 30

# Middle Eastern
python musigen.py --prompt "middle eastern with oud" --duration 40 --output middle_eastern.wav
```

## ⚙️ Parameters Guide

### 🎵 Prompt Engineering
**Good prompts include:**
- **Genre**: "jazz", "electronic", "rock", "ambient"
- **Instruments**: "with piano", "guitar solo", "saxophone"
- **Mood**: "upbeat", "melancholic", "energetic", "peaceful"
- **Style details**: "minimal", "atmospheric", "driving", "improvised"

**Examples:**
- `"smooth jazz with piano and soft drums"`
- `"atmospheric ambient with reverb"`
- `"upbeat electronic dance with synthesizer"`
- `"melancholic indie rock with guitar"`

### 🥁 BPM Guidelines
- **60-80**: Slow/ambient/ballads
- **80-100**: Medium/chill/folk
- **100-120**: Standard/pop/rock
- **120-140**: Dance/electronic/jazz
- **140+**: Fast/techno/drum & bass

### 🎨 Temperature Settings
- **0.1-0.5**: More predictable, structured
- **0.6-1.0**: Balanced creativity (recommended)
- **1.1-1.5**: More experimental
- **1.6-2.0**: Very creative, unpredictable

## 🏆 Script Recommendations

### 🥇 **For Best Experience: `musigen_seamless.py`**
```bash
python musigen_seamless.py --prompt "Japanese city pop" --duration 20
```
- ✅ **No gaps** between chunks
- ✅ **Real-time** generation and playback
- ✅ **Smart buffering** - waits for enough chunks
- ✅ **Smooth transitions** using multiple audio channels

### 🥈 **For File Creation: `musigen.py`**
```bash
python musigen.py --prompt "ambient" --duration 60 --output ambient.wav
```
- ✅ **Perfect quality** - no playback interruptions
- ✅ **Reliable** - focuses only on generation
- ✅ **File output** - pure WAV creation

### 🥉 **For Quick Tests: `musigen_instant.py`**
```bash
python musigen_instant.py "smooth jazz" 15
```
- ✅ **Super simple** - minimal options
- ✅ **Fast setup** - just prompt and duration
- ✅ **Immediate playback** - starts playing right away

## 🎧 Playback Modes Explained

### 🎵 Seamless Real-Time (musigen_seamless.py)
- **How it works**: Generates chunks in background, buffers 2-3 chunks, then plays with overlap
- **Pros**: No gaps, real-time feel, best of both worlds
- **Cons**: Slight initial delay for buffering
- **Best for**: Live sessions, continuous listening

### 📦 Traditional Buffered (musigen_live_pygame.py default)
- **How it works**: Collects all chunks first, then plays as one continuous stream
- **Pros**: Perfect quality, no interruptions
- **Cons**: Must wait for full generation before playback starts
- **Best for**: Recording, presentations

### ⚡ Immediate Real-time (musigen_live_pygame.py --realtime)
- **How it works**: Plays each chunk immediately as it arrives
- **Pros**: Instant playback, lowest latency
- **Cons**: Has small gaps between chunks
- **Best for**: Experimentation, testing

## 🎼 Audio Format

- **Sample Rate**: 48,000 Hz
- **Bit Depth**: 16-bit
- **Channels**: Stereo (2)
- **Format**: WAV (uncompressed)

## 🚨 Troubleshooting

### Audio Issues
```bash
# If no sound, check audio system
pulseaudio --check -v

# Test with different players
python musigen.py --prompt "test" --duration 5 --output test.wav
aplay test.wav  # or paplay test.wav
```

### API Issues
- Ensure `key.txt` contains valid Gemini API key
- Check internet connection
- Verify API quota limits

### Installation Issues
```bash
# Reinstall dependencies
pip install --upgrade google-genai pygame numpy

# Check Python version
python --version  # Should be 3.7+
```

## ♾️ Infinite Generation Modes

### 🌊 What is "Infinite" Generation?

Traditional music generators create fixed-length songs. **Infinite generation** creates continuous, never-ending music streams that can run for hours, days, or forever!

### 🔄 How It Works

1. **Session-based**: Generates music in 60-second sessions
2. **Auto-reconnection**: Seamlessly starts new sessions when one ends
3. **Buffered playback**: Maintains continuous audio without gaps
4. **Graceful handling**: Manages API limits and connection issues

### 🎯 Infinity Use Cases

#### 🧘 **Background Ambience (Hours/Days)**
```bash
# Peaceful work environment
python musigen_endless.py "peaceful ambient for focus" --minutes 480  # 8 hours

# All-night ambient sleep music
python musigen_endless.py "deep sleep ambient" --minutes 600  # 10 hours
```

#### 🎧 **Live Streaming / Radio**
```bash
# Continuous electronic stream
python musigen_endless.py "electronic dance music"  # Forever

# Jazz radio station
python musigen_endless.py "smooth jazz" --bpm 100  # Forever
```

#### 🎨 **Creative Sessions**
```bash
# Evolving ambient for art/coding
python musigen_infinite.py --prompt "creative ambient" --mode evolving

# Dynamic electronic that changes style
python musigen_infinite.py --prompt "electronic" --mode evolving --session-duration 120
```

#### 🎪 **Live Events**
```bash
# Background music for events (6 hours)
python musigen_endless.py "light classical" --minutes 360

# Party music with evolution
python musigen_infinite.py --prompt "dance music" --mode evolving --bpm 128
```

### 🛠️ Infinity Control

#### **Method 1: Time Limits**
```bash
# Run for specific duration
python musigen_endless.py "ambient" --minutes 30
python musigen_endless.py "jazz" -m 120  # 2 hours
```

#### **Method 2: Session Limits**
```bash
# Run for X sessions (each ~60 seconds)
python musigen_infinite.py --prompt "electronic" --max-sessions 10
```

#### **Method 3: Manual Control**
```bash
# Run until Ctrl+C
python musigen_endless.py "peaceful ambient"
# Press Ctrl+C when you want to stop
```

#### **Method 4: Dynamic Control (Advanced)**
```bash
# Terminal 1: Start infinite generation
python musigen_infinite.py --prompt "ambient" --mode evolving

# Terminal 2: Control interface
python musigen_infinite_control.py
# Type: jazz, electronic, p custom prompt, etc.
```

## 🎯 Quick Examples for Testing

```bash
# Test 1: Quick jazz (10 seconds)
python musigen_instant.py "smooth jazz"

# Test 2: Electronic with playback (15 seconds)
python musigen_live_pygame.py --prompt "electronic" --duration 15

# Test 3: Save ambient music (20 seconds)
python musigen.py --prompt "ambient" --duration 20 --output test.wav

# Test 4: Real-time techno (10 seconds)
python musigen_live_pygame.py --prompt "minimal techno" --duration 10 --realtime

# Test 5: Infinite ambient (30 seconds for testing)
python musigen_endless.py "ambient" --minutes 0.5

# Test 6: Evolving music (5 sessions)
python musigen_infinite.py --prompt "electronic" --mode evolving --max-sessions 5
```

## 📝 Tips for Best Results

1. **Be specific with prompts**: "smooth jazz with piano" vs "jazz"
2. **Match BPM to genre**: 120 for rock, 140 for dance, 80 for ambient
3. **Use buffered mode** for presentations or recording
4. **Use real-time mode** for experimentation and live sessions
5. **Adjust temperature** based on desired creativity level
6. **Save good generations** with `--save` option

## 🎪 Creative Ideas

### Music Production Workflow
```bash
# Generate base track
python musigen.py --prompt "minimal techno foundation" --duration 120 --output base.wav

# Create atmospheric layer
python musigen.py --prompt "atmospheric ambient pad" --bpm 120 --duration 120 --output atmosphere.wav

# Add percussion elements
python musigen.py --prompt "electronic percussion" --bpm 120 --duration 120 --output drums.wav
```

### Live Performance
```bash
# Set 1: Ambient opening
python musigen_live_pygame.py --prompt "peaceful ambient intro" --duration 60 --realtime

# Set 2: Build energy
python musigen_live_pygame.py --prompt "progressive electronic" --bpm 110 --duration 60 --realtime

# Set 3: Peak energy
python musigen_live_pygame.py --prompt "high energy dance" --bpm 130 --duration 60 --realtime
```

### Study/Work Sessions
```bash
# Focus music (2 hours)
python musigen.py --prompt "minimal ambient for focus" --duration 7200 --output focus_session.wav

# Creative work
python musigen_live_pygame.py --prompt "inspiring ambient electronic" --duration 3600 --save creative.wav
```

## 🔬 Experimental Features

- **Real-time streaming**: Immediate audio playback
- **Multiple audio chunks**: Parallel processing
- **Dynamic prompting**: Change style mid-generation (coming soon)
- **Live controls**: Real-time BPM/temperature adjustment (coming soon)

## 📄 License

This project uses Google's Gemini API. Please review Google's terms of service and usage policies. Generated music includes watermarking for responsible AI usage.

---

**🎵 Happy Music Making! 🎵**

*Generate infinite musical possibilities with the power of AI!*
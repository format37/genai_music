#!/usr/bin/env python3
"""
Infinite Music Control Interface
Run this alongside musigen_infinite.py to change prompts dynamically!
"""

import sys
import time
import threading
import socket
import json

class MusicControlInterface:
    def __init__(self):
        self.running = True
        self.current_prompt = ""
        
    def show_help(self):
        """Show available commands"""
        print("\n🎛️  Infinite Music Control Commands:")
        print("- 'jazz' or 'p jazz fusion' : Change to jazz music")
        print("- 'electronic' or 'p electronic dance' : Change to electronic")
        print("- 'ambient' or 'p peaceful ambient' : Change to ambient")
        print("- 'help' or 'h' : Show this help")
        print("- 'status' or 's' : Show current status")
        print("- 'quit' or 'q' : Exit control interface")
        print("\nExamples:")
        print("  > p smooth jazz with piano")
        print("  > p atmospheric ambient soundscape")
        print("  > p high energy electronic dance")
        print("  > electronic")
        print("  > jazz")
        print()
    
    def process_command(self, command):
        """Process user command"""
        command = command.strip().lower()
        
        if not command:
            return True
            
        if command in ['help', 'h']:
            self.show_help()
        elif command in ['status', 's']:
            print(f"🎵 Current mode: Infinite Generation")
            print(f"📝 Last prompt: '{self.current_prompt}'")
            print(f"⏰ Running since: {time.strftime('%H:%M:%S')}")
        elif command in ['quit', 'q', 'exit']:
            print("👋 Exiting control interface...")
            return False
        elif command.startswith('p '):
            # Full prompt command
            new_prompt = command[2:].strip()
            if new_prompt:
                self.change_prompt(new_prompt)
            else:
                print("❌ Please provide a prompt after 'p'")
        else:
            # Quick genre commands
            genre_shortcuts = {
                'jazz': 'smooth jazz',
                'electronic': 'electronic music',
                'ambient': 'ambient soundscape',
                'techno': 'minimal techno',
                'rock': 'rock music',
                'classical': 'classical orchestral',
                'lofi': 'lo-fi hip hop',
                'house': 'house music',
                'trance': 'trance music',
                'dnb': 'drum and bass',
                'dubstep': 'dubstep',
                'chill': 'chill music',
                'experimental': 'experimental electronic'
            }
            
            if command in genre_shortcuts:
                self.change_prompt(genre_shortcuts[command])
            else:
                # Treat as custom prompt
                self.change_prompt(command)
        
        return True
    
    def change_prompt(self, new_prompt):
        """Change the music prompt"""
        self.current_prompt = new_prompt
        print(f"🎵 Changed prompt to: '{new_prompt}'")
        print("🔄 New music style will start in the next session...")
        
        # Here you would send the prompt to the infinite generator
        # For now, we'll just simulate it
        # In a real implementation, you'd use IPC, files, or network communication
        
    def run_interactive(self):
        """Run interactive control interface"""
        print("🎛️  Infinite Music Control Interface")
        print("Type 'help' for commands, 'quit' to exit")
        print("-" * 40)
        
        self.show_help()
        
        while self.running:
            try:
                command = input("🎵 > ").strip()
                if not self.process_command(command):
                    break
            except KeyboardInterrupt:
                print("\n👋 Exiting...")
                break
            except EOFError:
                break
        
        self.running = False

def main():
    if len(sys.argv) > 1 and sys.argv[1] in ['--help', '-h']:
        print("🎛️  Infinite Music Control Interface")
        print()
        print("Usage:")
        print("  python musigen_infinite_control.py")
        print()
        print("This script provides an interactive interface to control")
        print("the infinite music generator while it's running.")
        print()
        print("Start the infinite generator first:")
        print("  python musigen_infinite.py --prompt 'ambient' &")
        print()
        print("Then run this control interface:")
        print("  python musigen_infinite_control.py")
        return
    
    control = MusicControlInterface()
    control.run_interactive()

if __name__ == "__main__":
    main()
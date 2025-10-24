#!/usr/bin/env python3
"""
Samba Wizard - A Python-curses based script for setting up Samba on Linux servers

Author: liminalFrog
License: MIT
"""

import curses
import json
import os
import sys
import subprocess
from typing import Dict, Any, Optional


class SambaWizard:
    def __init__(self, stdscr):
        self.stdscr = stdscr
        self.height, self.width = stdscr.getmaxyx()
        self.config = {}
        
        # Initialize colors
        curses.start_color()
        curses.init_pair(1, curses.COLOR_WHITE, curses.COLOR_BLACK)
        curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)
        curses.init_pair(3, curses.COLOR_YELLOW, curses.COLOR_BLACK)
        curses.init_pair(4, curses.COLOR_GREEN, curses.COLOR_BLACK)
        curses.init_pair(5, curses.COLOR_RED, curses.COLOR_BLACK)
        
        # Hide cursor
        curses.curs_set(0)
        
    def draw_ascii_art(self):
        """Draw the ASCII art header"""
        ascii_lines = [
            "███████  █████  ███    ███ ██████   █████      ██     ██ ██ ███████  █████  ██████  ██████  ",
            "██      ██   ██ ████  ████ ██   ██ ██   ██     ██     ██ ██    ███  ██   ██ ██   ██ ██   ██ ",
            "███████ ███████ ██ ████ ██ ██████  ███████     ██  █  ██ ██   ███   ███████ ██████  ██   ██ ",
            "     ██ ██   ██ ██  ██  ██ ██   ██ ██   ██     ██ ███ ██ ██  ███    ██   ██ ██   ██ ██   ██ ",
            "███████ ██   ██ ██      ██ ██████  ██   ██      ███ ███  ██ ███████ ██   ██ ██   ██ ██████  ",
            "                                                                                            ",
            "                                                                                            "
        ]
        
        start_y = 2
        for i, line in enumerate(ascii_lines):
            if start_y + i < self.height - 1:
                # Center the ASCII art
                x_pos = max(0, (self.width - len(line)) // 2)
                try:
                    self.stdscr.addstr(start_y + i, x_pos, line, curses.color_pair(2))
                except curses.error:
                    pass  # Ignore if line is too long for screen
    
    def draw_menu(self):
        """Draw the main menu"""
        menu_items = [
            "",
            "MAIN MENU",
            "1)  Initiate Setup",
            "2)  Import JSON",
            "3)  Export as JSON",
            "4)  Exit",
            "",
            "(c) liminalFrog | MIT License"
        ]
        
        start_y = 12
        start_x = self.width - 40  # Right align the menu
        
        for i, item in enumerate(menu_items):
            try:
                if item == "MAIN MENU":
                    self.stdscr.addstr(start_y + i, start_x, item, curses.color_pair(3) | curses.A_BOLD)
                elif item.startswith("(c)"):
                    self.stdscr.addstr(start_y + i, start_x, item, curses.color_pair(1))
                elif item and item[0].isdigit():
                    self.stdscr.addstr(start_y + i, start_x, item, curses.color_pair(4))
                else:
                    self.stdscr.addstr(start_y + i, start_x, item, curses.color_pair(1))
            except curses.error:
                pass
    
    def show_message(self, message: str, color_pair: int = 1):
        """Show a message at the bottom of the screen"""
        try:
            self.stdscr.addstr(self.height - 2, 2, " " * (self.width - 4))  # Clear line
            self.stdscr.addstr(self.height - 2, 2, message[:self.width - 4], curses.color_pair(color_pair))
        except curses.error:
            pass
    
    def get_user_input(self, prompt: str) -> str:
        """Get user input with a prompt"""
        curses.curs_set(1)  # Show cursor
        curses.echo()
        
        try:
            self.stdscr.addstr(self.height - 3, 2, " " * (self.width - 4))  # Clear line
            self.stdscr.addstr(self.height - 3, 2, prompt, curses.color_pair(3))
            self.stdscr.refresh()
            
            # Get input
            input_str = self.stdscr.getstr(self.height - 3, 2 + len(prompt)).decode('utf-8')
            
        except (curses.error, UnicodeDecodeError):
            input_str = ""
        finally:
            curses.noecho()
            curses.curs_set(0)  # Hide cursor
            
        return input_str.strip()
    
    def initiate_setup(self):
        """Handle the Samba setup process"""
        self.stdscr.clear()
        self.draw_ascii_art()
        
        setup_title = "SAMBA SETUP WIZARD"
        title_x = (self.width - len(setup_title)) // 2
        try:
            self.stdscr.addstr(12, title_x, setup_title, curses.color_pair(3) | curses.A_BOLD)
        except curses.error:
            pass
        
        # Get configuration parameters
        configs = {}
        
        # Server name
        configs['server_name'] = self.get_user_input("Server Name: ")
        if not configs['server_name']:
            self.show_message("Setup cancelled - Server name is required", 5)
            self.stdscr.getch()
            return
        
        # Workgroup
        configs['workgroup'] = self.get_user_input("Workgroup [WORKGROUP]: ") or "WORKGROUP"
        
        # Share name
        configs['share_name'] = self.get_user_input("Share Name [shared]: ") or "shared"
        
        # Share path
        configs['share_path'] = self.get_user_input("Share Path [/srv/samba/shared]: ") or "/srv/samba/shared"
        
        # Security level
        self.show_message("Security: 1=User, 2=Share [1]: ", 3)
        security_choice = self.get_user_input("")
        configs['security'] = "user" if security_choice != "2" else "share"
        
        # Save configuration
        self.config = configs
        
        # Show configuration summary
        self.show_config_summary()
        
        # Ask for confirmation
        confirm = self.get_user_input("Apply configuration? (y/N): ")
        if confirm.lower() == 'y':
            self.apply_samba_config()
        else:
            self.show_message("Configuration saved but not applied", 3)
            self.stdscr.getch()
    
    def show_config_summary(self):
        """Display the current configuration"""
        self.stdscr.clear()
        self.draw_ascii_art()
        
        summary_title = "CONFIGURATION SUMMARY"
        title_x = (self.width - len(summary_title)) // 2
        try:
            self.stdscr.addstr(12, title_x, summary_title, curses.color_pair(3) | curses.A_BOLD)
        except curses.error:
            pass
        
        y_pos = 14
        for key, value in self.config.items():
            line = f"{key.replace('_', ' ').title()}: {value}"
            try:
                self.stdscr.addstr(y_pos, 4, line, curses.color_pair(1))
                y_pos += 1
            except curses.error:
                break
        
        self.stdscr.refresh()
    
    def apply_samba_config(self):
        """Generate and apply Samba configuration"""
        try:
            # Generate smb.conf content
            smb_conf = self.generate_smb_conf()
            
            # Create backup of existing config
            backup_cmd = "sudo cp /etc/samba/smb.conf /etc/samba/smb.conf.backup"
            subprocess.run(backup_cmd, shell=True, check=True)
            
            # Write new configuration
            with open('/tmp/smb.conf.new', 'w') as f:
                f.write(smb_conf)
            
            # Move to proper location
            move_cmd = "sudo mv /tmp/smb.conf.new /etc/samba/smb.conf"
            subprocess.run(move_cmd, shell=True, check=True)
            
            # Create share directory
            mkdir_cmd = f"sudo mkdir -p {self.config['share_path']}"
            subprocess.run(mkdir_cmd, shell=True, check=True)
            
            # Set permissions
            chmod_cmd = f"sudo chmod 755 {self.config['share_path']}"
            subprocess.run(chmod_cmd, shell=True, check=True)
            
            # Restart Samba services
            restart_cmd = "sudo systemctl restart smbd nmbd"
            subprocess.run(restart_cmd, shell=True, check=True)
            
            self.show_message("Samba configuration applied successfully!", 4)
            
        except subprocess.CalledProcessError as e:
            self.show_message(f"Error applying configuration: {e}", 5)
        except Exception as e:
            self.show_message(f"Unexpected error: {e}", 5)
        
        self.stdscr.getch()
    
    def generate_smb_conf(self) -> str:
        """Generate smb.conf content"""
        conf = f"""[global]
    workgroup = {self.config['workgroup']}
    server string = {self.config['server_name']}
    security = {self.config['security']}
    map to guest = bad user
    dns proxy = no

[{self.config['share_name']}]
    path = {self.config['share_path']}
    browsable = yes
    writable = yes
    guest ok = yes
    read only = no
    create mask = 0755
"""
        return conf
    
    def import_json_config(self):
        """Import configuration from JSON file"""
        filename = self.get_user_input("JSON file path: ")
        if not filename:
            self.show_message("Import cancelled", 3)
            self.stdscr.getch()
            return
        
        try:
            with open(filename, 'r') as f:
                self.config = json.load(f)
            self.show_message(f"Configuration imported from {filename}", 4)
        except FileNotFoundError:
            self.show_message(f"File not found: {filename}", 5)
        except json.JSONDecodeError:
            self.show_message("Invalid JSON format", 5)
        except Exception as e:
            self.show_message(f"Error importing: {e}", 5)
        
        self.stdscr.getch()
    
    def export_json_config(self):
        """Export current configuration to JSON file"""
        if not self.config:
            self.show_message("No configuration to export", 3)
            self.stdscr.getch()
            return
        
        filename = self.get_user_input("Export filename [samba_config.json]: ") or "samba_config.json"
        
        try:
            with open(filename, 'w') as f:
                json.dump(self.config, f, indent=2)
            self.show_message(f"Configuration exported to {filename}", 4)
        except Exception as e:
            self.show_message(f"Error exporting: {e}", 5)
        
        self.stdscr.getch()
    
    def run(self):
        """Main application loop"""
        while True:
            self.stdscr.clear()
            self.draw_ascii_art()
            self.draw_menu()
            
            self.show_message("Select an option (1-4): ", 3)
            self.stdscr.refresh()
            
            try:
                key = self.stdscr.getch()
                
                if key == ord('1'):
                    self.initiate_setup()
                elif key == ord('2'):
                    self.import_json_config()
                elif key == ord('3'):
                    self.export_json_config()
                elif key == ord('4') or key == ord('q') or key == 27:  # 4, q, or ESC
                    break
                else:
                    self.show_message("Invalid option. Please select 1-4.", 5)
                    self.stdscr.getch()
                    
            except KeyboardInterrupt:
                break


def main(stdscr):
    """Main function for curses application"""
    wizard = SambaWizard(stdscr)
    wizard.run()


if __name__ == "__main__":
    # Check if running on Linux
    if os.name != 'posix':
        print("This script is designed to run on Linux systems.")
        sys.exit(1)
    
    # Check for root privileges for actual configuration
    if len(sys.argv) > 1 and sys.argv[1] == "--check-root":
        if os.geteuid() != 0:
            print("Root privileges required for applying Samba configuration.")
            print("Run with 'sudo python3 samba-wizard.py' to apply changes.")
            sys.exit(1)
    
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        print("\nExiting Samba Wizard...")
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
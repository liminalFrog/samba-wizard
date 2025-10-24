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
            "2)  System Check",
            "3)  Import JSON",
            "4)  Export as JSON",
            "5)  Exit",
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
    
    def check_samba_installed(self) -> bool:
        """Check if Samba is installed"""
        try:
            subprocess.run(["which", "smbd"], check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError:
            return False
    
    def install_samba(self):
        """Install Samba package"""
        self.show_message("Installing Samba... This may take a few minutes.", 3)
        self.stdscr.refresh()
        
        try:
            # Try to detect the package manager and install
            if os.path.exists("/usr/bin/apt"):
                # Debian/Ubuntu
                subprocess.run(["sudo", "apt", "update"], check=True)
                subprocess.run(["sudo", "apt", "install", "-y", "samba"], check=True)
            elif os.path.exists("/usr/bin/yum"):
                # CentOS/RHEL
                subprocess.run(["sudo", "yum", "install", "-y", "samba"], check=True)
            elif os.path.exists("/usr/bin/dnf"):
                # Fedora
                subprocess.run(["sudo", "dnf", "install", "-y", "samba"], check=True)
            elif os.path.exists("/usr/bin/pacman"):
                # Arch Linux
                subprocess.run(["sudo", "pacman", "-S", "--noconfirm", "samba"], check=True)
            else:
                raise Exception("Unsupported package manager. Please install Samba manually.")
            
            self.show_message("Samba installed successfully!", 4)
            return True
            
        except subprocess.CalledProcessError as e:
            self.show_message(f"Failed to install Samba: {e}", 5)
            return False
        except Exception as e:
            self.show_message(f"Installation error: {e}", 5)
            return False
    
    def configure_firewall(self):
        """Configure UFW firewall for Samba"""
        try:
            # Check if UFW is installed
            subprocess.run(["which", "ufw"], check=True, capture_output=True)
            
            # Enable UFW if not already enabled
            subprocess.run(["sudo", "ufw", "--force", "enable"], check=True, capture_output=True)
            
            # Allow Samba ports
            subprocess.run(["sudo", "ufw", "allow", "samba"], check=True)
            # Alternative specific ports if 'samba' rule doesn't work
            subprocess.run(["sudo", "ufw", "allow", "137"], check=True)
            subprocess.run(["sudo", "ufw", "allow", "138"], check=True) 
            subprocess.run(["sudo", "ufw", "allow", "139"], check=True)
            subprocess.run(["sudo", "ufw", "allow", "445"], check=True)
            
            self.show_message("Firewall configured for Samba", 4)
            return True
            
        except subprocess.CalledProcessError:
            # UFW not installed or other error - continue without it
            self.show_message("UFW not available - configure firewall manually", 3)
            return False
        except Exception as e:
            self.show_message(f"Firewall configuration warning: {e}", 3)
            return False

    def apply_samba_config(self):
        """Generate and apply Samba configuration"""
        try:
            # Check if Samba is installed
            if not self.check_samba_installed():
                self.show_message("Samba not found. Installing...", 3)
                self.stdscr.refresh()
                if not self.install_samba():
                    self.show_message("Cannot proceed without Samba installation", 5)
                    self.stdscr.getch()
                    return
            
            # Stop services first to avoid conflicts
            self.show_message("Stopping Samba services...", 3)
            self.stdscr.refresh()
            try:
                subprocess.run(["sudo", "systemctl", "stop", "smbd", "nmbd"], 
                             check=False, capture_output=True)
            except:
                pass  # Services might not be running
            
            # Generate smb.conf content
            smb_conf = self.generate_smb_conf()
            
            # Test configuration before applying
            self.show_message("Testing configuration...", 3)
            self.stdscr.refresh()
            if not self.test_samba_config():
                self.show_message("Configuration test failed - setup aborted", 5)
                self.stdscr.getch()
                return
            
            # Create backup of existing config if it exists
            if os.path.exists("/etc/samba/smb.conf"):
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
            
            # Set proper permissions for Samba share
            chmod_cmd = f"sudo chmod 755 {self.config['share_path']}"
            subprocess.run(chmod_cmd, shell=True, check=True)
            
            # Set SELinux context if SELinux is enabled
            try:
                subprocess.run(["sudo", "setsebool", "-P", "samba_enable_home_dirs", "on"], 
                             check=False, capture_output=True)
                subprocess.run(["sudo", "semanage", "fcontext", "-a", "-t", "samba_share_t", 
                               f"{self.config['share_path']}(/.*)?"], 
                             check=False, capture_output=True)
                subprocess.run(["sudo", "restorecon", "-R", self.config['share_path']], 
                             check=False, capture_output=True)
            except:
                pass  # SELinux might not be installed/enabled
            
            # Configure firewall
            self.show_message("Configuring firewall...", 3)
            self.stdscr.refresh()
            self.configure_firewall()
            
            # Reload systemd daemon
            self.show_message("Reloading systemd daemon...", 3)
            self.stdscr.refresh()
            subprocess.run(["sudo", "systemctl", "daemon-reload"], check=True)
            
            # Enable and start Samba services
            self.show_message("Starting Samba services...", 3)
            self.stdscr.refresh()
            subprocess.run(["sudo", "systemctl", "enable", "smbd", "nmbd"], check=True)
            subprocess.run(["sudo", "systemctl", "start", "smbd"], check=True)
            subprocess.run(["sudo", "systemctl", "start", "nmbd"], check=True)
            
            # Verify services are running
            smbd_status = subprocess.run(["sudo", "systemctl", "is-active", "smbd"], 
                                       capture_output=True, text=True)
            nmbd_status = subprocess.run(["sudo", "systemctl", "is-active", "nmbd"], 
                                       capture_output=True, text=True)
            
            if smbd_status.stdout.strip() == "active" and nmbd_status.stdout.strip() == "active":
                self.show_message("Samba configuration applied successfully!", 4)
            else:
                self.show_message("Configuration applied but services may need manual start", 3)
            
        except subprocess.CalledProcessError as e:
            self.show_message(f"Error applying configuration: {e}", 5)
        except Exception as e:
            self.show_message(f"Unexpected error: {e}", 5)
        
        self.stdscr.getch()

    def system_check(self):
        """Perform system compatibility and requirements check"""
        self.stdscr.clear()
        self.draw_ascii_art()
        
        check_title = "SYSTEM CHECK"
        title_x = (self.width - len(check_title)) // 2
        try:
            self.stdscr.addstr(12, title_x, check_title, curses.color_pair(3) | curses.A_BOLD)
        except curses.error:
            pass
        
        checks = []
        y_pos = 14
        
        # Check OS
        if os.name == 'posix':
            checks.append(("Operating System", "Linux ✓", 4))
        else:
            checks.append(("Operating System", "Not Linux ✗", 5))
        
        # Check if running as root
        try:
            is_root = os.geteuid() == 0
            if is_root:
                checks.append(("Root Privileges", "Available ✓", 4))
            else:
                checks.append(("Root Privileges", "Run with sudo for setup ⚠", 3))
        except AttributeError:
            checks.append(("Root Privileges", "Cannot determine", 3))
        
        # Check Samba installation
        if self.check_samba_installed():
            checks.append(("Samba Package", "Installed ✓", 4))
        else:
            checks.append(("Samba Package", "Not installed - will auto-install", 3))
        
        # Check UFW firewall
        try:
            subprocess.run(["which", "ufw"], check=True, capture_output=True)
            checks.append(("UFW Firewall", "Available ✓", 4))
        except subprocess.CalledProcessError:
            checks.append(("UFW Firewall", "Not available ⚠", 3))
        
        # Check systemd
        try:
            subprocess.run(["which", "systemctl"], check=True, capture_output=True)
            checks.append(("Systemd", "Available ✓", 4))
        except subprocess.CalledProcessError:
            checks.append(("Systemd", "Not available ✗", 5))
        
        # Check package managers
        package_managers = []
        for pm in ["/usr/bin/apt", "/usr/bin/yum", "/usr/bin/dnf", "/usr/bin/pacman"]:
            if os.path.exists(pm):
                package_managers.append(os.path.basename(pm))
        
        if package_managers:
            checks.append(("Package Manager", f"{', '.join(package_managers)} ✓", 4))
        else:
            checks.append(("Package Manager", "None detected ✗", 5))
        
        # Display checks
        for check_name, status, color in checks:
            try:
                line = f"{check_name:20}: {status}"
                self.stdscr.addstr(y_pos, 4, line, curses.color_pair(color))
                y_pos += 1
            except curses.error:
                break
        
        # Show summary
        y_pos += 1
        try:
            failed_checks = sum(1 for _, _, color in checks if color == 5)
            if failed_checks == 0:
                self.stdscr.addstr(y_pos, 4, "System ready for Samba setup!", curses.color_pair(4))
            else:
                self.stdscr.addstr(y_pos, 4, f"System has {failed_checks} critical issue(s)", curses.color_pair(5))
        except curses.error:
            pass
        
        self.show_message("Press any key to return to main menu", 1)
        self.stdscr.refresh()
        self.stdscr.getch()
    
    def generate_smb_conf(self) -> str:
        """Generate smb.conf content"""
        conf = f"""[global]
    workgroup = {self.config['workgroup']}
    server string = {self.config['server_name']}
    netbios name = {self.config['server_name'].upper()}
    security = {self.config['security']}
    map to guest = bad user
    guest account = nobody
    dns proxy = no
    
    # Logging
    log file = /var/log/samba/log.%m
    max log size = 1000
    log level = 0
    
    # Performance
    socket options = TCP_NODELAY IPTOS_LOWDELAY SO_RCVBUF=524288 SO_SNDBUF=524288
    load printers = no
    printing = bsd
    printcap name = /dev/null
    disable spoolss = yes
    
    # Security
    server role = standalone server
    encrypt passwords = yes
    passdb backend = tdbsam
    obey pam restrictions = yes
    unix password sync = yes
    passwd program = /usr/bin/passwd %u
    passwd chat = *Enter\snew\s*\spassword:* %n\n *Retype\snew\s*\spassword:* %n\n *password\supdated\ssuccessfully* .
    pam password change = yes

[{self.config['share_name']}]
    comment = {self.config['server_name']} shared folder
    path = {self.config['share_path']}
    browsable = yes
    writable = yes
    guest ok = yes
    read only = no
    create mask = 0775
    directory mask = 0775
    force user = nobody
    force group = nogroup
"""
        return conf
    
    def test_samba_config(self) -> bool:
        """Test the Samba configuration before applying"""
        try:
            # Write temporary config
            with open('/tmp/smb.conf.test', 'w') as f:
                f.write(self.generate_smb_conf())
            
            # Test the configuration
            result = subprocess.run(
                ["testparm", "-s", "/tmp/smb.conf.test"],
                capture_output=True,
                text=True,
                check=True
            )
            
            # Clean up
            os.remove('/tmp/smb.conf.test')
            return True
            
        except subprocess.CalledProcessError as e:
            self.show_message(f"Configuration test failed: {e}", 5)
            return False
        except Exception as e:
            self.show_message(f"Error testing configuration: {e}", 5)
            return False
    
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
            
            self.show_message("Select an option (1-5): ", 3)
            self.stdscr.refresh()
            
            try:
                key = self.stdscr.getch()
                
                if key == ord('1'):
                    self.initiate_setup()
                elif key == ord('2'):
                    self.system_check()
                elif key == ord('3'):
                    self.import_json_config()
                elif key == ord('4'):
                    self.export_json_config()
                elif key == ord('5') or key == ord('q') or key == 27:  # 5, q, or ESC
                    break
                else:
                    self.show_message("Invalid option. Please select 1-5.", 5)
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
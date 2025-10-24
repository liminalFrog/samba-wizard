# Samba Wizard

```
███████  █████  ███    ███ ██████   █████      ██     ██ ██ ███████  █████  ██████  ██████  
██      ██   ██ ████  ████ ██   ██ ██   ██     ██     ██ ██    ███  ██   ██ ██   ██ ██   ██ 
███████ ███████ ██ ████ ██ ██████  ███████     ██  █  ██ ██   ███   ███████ ██████  ██   ██ 
     ██ ██   ██ ██  ██  ██ ██   ██ ██   ██     ██ ███ ██ ██  ███    ██   ██ ██   ██ ██   ██ 
███████ ██   ██ ██      ██ ██████  ██   ██      ███ ███  ██ ███████ ██   ██ ██   ██ ██████  
```

A Python-curses based interactive script for easily setting up Samba file servers on Linux systems.

## Features

- **Interactive Curses Interface**: Beautiful terminal-based UI with ASCII art styling
- **Easy Samba Setup**: Step-by-step wizard for configuring Samba shares
- **Configuration Management**: Import/export configurations as JSON files
- **Automatic Service Management**: Handles Samba service restart and directory creation
- **Safety Features**: Creates backups of existing configurations
- **Root Privilege Handling**: Smart detection of required permissions

## Requirements

- **Operating System**: Linux (any distribution with systemd)
- **Python**: 3.6 or higher
- **Samba**: Must be installed on the system
- **Privileges**: Root access required for applying configurations

## Installation

### Quick Install

1. Clone or download the repository:
```bash
git clone <repository-url>
cd samba-wizard
```

2. Make the script executable:
```bash
chmod +x samba-wizard.py
```

3. Run the wizard:
```bash
python3 samba-wizard.py
```

### Using Virtual Environment (Recommended)

1. Create and activate a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Linux/Mac
# or
venv\Scripts\activate     # On Windows (for development)
```

2. Install dependencies (optional - script uses only standard library):
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the wizard with:
```bash
python3 samba-wizard.py
```

For applying configurations, you'll need root privileges:
```bash
sudo python3 samba-wizard.py
```

### Menu Options

The main menu provides four options:

1. **Initiate Setup**: Start the interactive Samba configuration wizard
2. **Import JSON**: Load a previously saved configuration from a JSON file
3. **Export as JSON**: Save the current configuration to a JSON file
4. **Exit**: Quit the application

### Configuration Wizard

The setup wizard will guide you through:

1. **Server Name**: The name of your Samba server
2. **Workgroup**: Windows workgroup name (default: WORKGROUP)
3. **Share Name**: Name of the file share (default: shared)
4. **Share Path**: Directory path to share (default: /srv/samba/shared)
5. **Security Level**: User-level or share-level security

### JSON Configuration Format

Configurations are saved in JSON format:

```json
{
  "server_name": "MyServer",
  "workgroup": "WORKGROUP",
  "share_name": "shared",
  "share_path": "/srv/samba/shared",
  "security": "user"
}
```

## What the Wizard Does

When you apply a configuration, the wizard:

1. **Creates Backup**: Saves your existing `/etc/samba/smb.conf` as `/etc/samba/smb.conf.backup`
2. **Generates Configuration**: Creates a new `smb.conf` based on your settings
3. **Creates Directories**: Makes the share directory with proper permissions
4. **Restarts Services**: Restarts `smbd` and `nmbd` services
5. **Validates Setup**: Confirms the configuration was applied successfully

## Example smb.conf Output

```ini
[global]
    workgroup = WORKGROUP
    server string = MyServer
    security = user
    map to guest = bad user
    dns proxy = no

[shared]
    path = /srv/samba/shared
    browsable = yes
    writable = yes
    guest ok = yes
    read only = no
    create mask = 0755
```

## Keyboard Controls

- **1-4**: Select menu options
- **q**: Quit the application
- **ESC**: Exit/cancel current operation
- **Ctrl+C**: Force quit

## Safety Features

- **Automatic Backups**: Original configurations are preserved
- **Permission Checks**: Warns if root privileges are needed
- **Input Validation**: Ensures required fields are provided
- **Error Handling**: Graceful handling of system errors

## Troubleshooting

### Common Issues

**"Permission denied" errors:**
```bash
sudo python3 samba-wizard.py
```

**Samba not installed:**
```bash
# Ubuntu/Debian
sudo apt install samba

# CentOS/RHEL/Fedora
sudo yum install samba
# or
sudo dnf install samba
```

**Services not starting:**
```bash
sudo systemctl status smbd
sudo systemctl status nmbd
sudo journalctl -u smbd
```

### Manual Configuration Check

Verify your configuration:
```bash
sudo testparm /etc/samba/smb.conf
```

Check if services are running:
```bash
sudo systemctl status smbd nmbd
```

## Development

### Project Structure

```
samba-wizard/
├── samba-wizard.py      # Main application
├── requirements.txt     # Dependencies (minimal)
├── README.md           # This file
├── .gitignore          # Git ignore rules
└── venv/              # Virtual environment
```

### Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly on a Linux system
5. Submit a pull request

### Testing

The wizard can be tested safely by:

1. Running without root privileges (configuration won't be applied)
2. Using the JSON export/import features
3. Testing the UI navigation

## License

MIT License - see the license text in the script header.

## Author

Created by liminalFrog

## Disclaimer

This tool modifies system configuration files. Always:
- Test in a development environment first
- Review generated configurations before applying
- Keep backups of important data
- Understand the security implications of your Samba setup

Use at your own risk. The authors are not responsible for any system damage or security issues.
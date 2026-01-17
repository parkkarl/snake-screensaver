# Snake Screensaver

A minimal snake screensaver for Linux with OLED-friendly pure black background.

## Features

- Pure black background (pixels turn off on OLED displays)
- Auto-play mode: snake moves automatically and chases food
- Manual mode: use arrow keys to control the snake
- Snake grows when eating food in manual mode
- Automatically returns to auto-play after 10 seconds of no input
- Idle daemon for GNOME: automatically starts screensaver after 2 minutes of inactivity

## Requirements

- Python 3
- pygame
- PyGObject (for idle daemon, included in most GNOME installations)
- GNOME desktop environment (for idle daemon)

## Installation

### Fedora

```bash
sudo dnf install python3-pygame
```

### Ubuntu/Debian

```bash
sudo apt install python3-pygame
```

### pip

```bash
pip install pygame
```

## Usage

### Manual start

```bash
python3 snake-screensaver.py
```

Press ESC to exit.

### Controls

- Arrow keys: control the snake (activates manual mode)
- ESC: exit screensaver

### Auto-start on idle (GNOME only)

1. Copy files to your local bin:

```bash
mkdir -p ~/.local/bin
cp snake-screensaver.py ~/.local/bin/snake-screensaver
cp snake-idle-daemon.py ~/.local/bin/snake-idle-daemon
chmod +x ~/.local/bin/snake-screensaver
chmod +x ~/.local/bin/snake-idle-daemon
```

2. Create systemd user service:

```bash
mkdir -p ~/.config/systemd/user

cat > ~/.config/systemd/user/snake-screensaver.service << 'EOF'
[Unit]
Description=Snake Screensaver Idle Daemon
After=graphical-session.target

[Service]
Type=simple
ExecStart=%h/.local/bin/snake-idle-daemon
Restart=on-failure
RestartSec=5

[Install]
WantedBy=graphical-session.target
EOF
```

3. Enable and start the service:

```bash
systemctl --user daemon-reload
systemctl --user enable --now snake-screensaver.service
```

### Disable auto-start

```bash
systemctl --user disable --now snake-screensaver.service
```

## Configuration

Edit `snake-screensaver.py` to change settings:

```python
CELL_SIZE = 20          # Size of each cell in pixels
SNAKE_COLOR = (140, 140, 140)  # Snake color (R, G, B)
FOOD_COLOR = (140, 140, 140)   # Food color (R, G, B)
FPS_AUTO = 6            # Speed in auto mode
FPS_MANUAL = 10         # Speed in manual mode
AUTO_TIMEOUT = 10000    # Milliseconds before returning to auto mode
```

Edit `snake-idle-daemon.py` to change idle timeout:

```python
IDLE_TIMEOUT_MS = 120000  # 2 minutes in milliseconds
```

## License

MIT

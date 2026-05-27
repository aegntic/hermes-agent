# VNC + noVNC VPS Access Pattern

## When to use
When SSH's `PermitRootLogin` is blocked (Ubuntu 24.04 cloud images default), but you have VPS panel access. Enables full desktop/browser access to the VPS.

## Setup (on VPS)
```bash
# Install
apt-get install -y x11vnc websockify novnc

# Set password
x11vnc -storepasswd poly2024 ~/.vnc/passwd

# Start x11vnc on :99, localhost only
x11vnc -display :99 -forever -shared -noxdamage -rfbport 5901 -localhost -rfbauth ~/.vnc/passwd &

# Start noVNC websockify proxy (localhost only)
websockify 127.0.0.1:6080 --web=/usr/share/novnc/ localhost:5901 &
```

TigerVNC's `vncpasswd` uses DES-encrypted passwords. The old Python XOR-with-static-key method (RealVNC-compatible) won't work. Use `x11vnc -storepasswd` instead — simpler and compatible with noVNC.

## Connect locally (SSH tunnel)
```bash
ssh -L 6080:127.0.0.1:6080 root@VPS_IP
# Open http://localhost:6080/vnc.html in browser
# VNC password: poly2024
```

## CloakBrowser access over tunnel
```python
from cloakbrowser import launch
browser = launch(headless=True, humanize=True)
page = browser.new_page()
page.goto('http://127.0.0.1:6080/vnc.html')
# noVNC auto-connects via WebSocket to localhost:6080
# Password input appears as modal dialog — fill and submit
```

## Pitfalls
- `--web=/usr/share/novnc/` must point to valid noVNC files. If directory listing appears instead of vnc.html, the path is wrong. Check: `ls /usr/share/novnc/vnc.html`
- noVNC password field is hidden (`display:none`) until the RFB handshake requests auth. Force with JS if needed.
- x11vnc needs a running X display (:99 or :0). If none exists, create one: `Xvfb :99 -screen 0 1280x720x24 &`
- The VNC password is NOT the same as the root password — it's set separately via `x11vnc -storepasswd`

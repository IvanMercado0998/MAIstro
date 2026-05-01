# Hardware Setup Guide – Raspberry Pi 5

## 📦 Bill of Materials (BOM)

| # | Item | Model | Cost | Purpose |
|---|------|-------|------|---------|
| 1 | SBC | Raspberry Pi 5 (8 GB) | $85 | Main compute |
| 2 | Power | USB-C 5V 4A GaN charger | $30 | Stable power, <90W |
| 3 | Microphone | InvenSense ICS-43434 MEMS | $12 | I²S digital audio input |
| 4 | Speaker | MAX98357A DAC + 4 Ω speaker | $8 | I²S audio output |
| 5 | Display | 7" Official Raspberry Pi Touchscreen | $80 | 800×480 capacitive touch |
| 6 | Storage | SanDisk Ultra 64 GB microSD | $12 | UHS-I, A2 rated |
| 7 | SSD (opt) | Crucial X8 500 GB USB-3 | $55 | Logs & data retention |
| 8 | TPU (opt) | Google Coral USB Edge-TPU | $70 | 4 TOPS acceleration |
| 9 | Enclosure | 3D-printed ABS case | $20 | Protection & mounting |
| 10 | Cables | Micro HDMI, USB-C, etc. | $10 | Connectivity |
| | **TOTAL (no TPU)** | | **~$312** | |
| | **WITH Edge-TPU** | | **~$382** | |

## 🔧 Wiring Diagram

### I²S Audio Connections (GPIO)

```
Raspberry Pi 5 GPIO Header
┌─────────────────────────────────────────────────┐
│  PIN 3V3    PIN 5V    PIN GND    PIN GND        │
│  PIN 2 (SDA)  PIN 3 (SCL)  [I²C for expansion]  │
│                                                  │
│  PIN 17 (GPIO17)     PIN 18 (GPIO18) ← BCK      │
│  PIN 22 (GPIO22)     PIN 23 (GPIO23) ← LRCK     │
│  PIN 24 (GPIO24)     PIN 25 (GPIO25) ← DATA/DIN │
│  PIN 26 (GPIO26)     PIN 27 (GPIO27)            │
│                                                  │
│  [Other pins...]                                │
└─────────────────────────────────────────────────┘

ICS-43434 Microphone Pinout:
  L+ (Left) ────────────→ 3.3V (PIN 1)
  L- (GND)  ────────────→ GND (PIN 6)
  CLK (SCK) ────────────→ GPIO 18 / I²S_CLK
  WS (LRCK) ────────────→ GPIO 19 / I²S_LRCK
  SD (DOUT) ────────────→ GPIO 21 / I²S_DIN
  
  ┌─ Note: Pin numbers vary by HAT. Check datasheet.
  └─ Use DT overlay: dtoverlay=i2s-mic,bitclock=24,frameclock=48

MAX98357A DAC Pinout:
  VDD (3.3V) ────────────→ 3.3V (PIN 1)
  GND        ────────────→ GND (PIN 6 or 9)
  BCLK (BCK) ────────────→ GPIO 18 / I²S_CLK
  LRCK (FS)  ────────────→ GPIO 19 / I²S_LRCK
  DIN (DATA) ────────────→ GPIO 21 / I²S_DOUT
  SD (Shutdown) [optional]
  Gain PIN [optional, pull HIGH for max gain]
  
Speaker:
  + (Red) ────────────→ MAX98357A OUT+
  - (Black) ────────────→ MAX98357A OUT- & GND
  (4 Ω, 2-4 W recommended)
```

## ⚙️ Operating System Setup

### 1. Flash Raspberry Pi OS

```bash
# Download Raspberry Pi Imager
# https://www.raspberrypi.com/software/

# Or use command line:
wget https://downloads.raspberrypi.org/raspios_arm64/images/raspios_arm64-2026-09-04/2026-09-04-raspios-bookworm-arm64-lite.img.xz

# Flash to microSD (Linux/Mac):
unxz 2026-09-04-raspios-bookworm-arm64-lite.img.xz
sudo dd if=2026-09-04-raspios-bookworm-arm64-lite.img of=/dev/sdX bs=4M status=progress

# Eject and insert into Pi 5
```

### 2. Boot & Initial Setup

```bash
# SSH into Pi (default user: pi, password: raspberry)
ssh pi@raspberrypi.local

# Change password
passwd

# Enable SSH permanently
sudo systemctl enable ssh
sudo systemctl start ssh

# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -sSL https://get.docker.com | sh
sudo usermod -aG docker pi
sudo systemctl enable docker
sudo systemctl start docker

# Install Docker Compose
sudo apt install -y docker-compose-plugin
```

### 3. Enable I²S Audio

Edit `/boot/config.txt`:
```bash
sudo nano /boot/config.txt
```

Add these lines:
```ini
# Enable I²S audio overlay
dtoverlay=i2s-mic,bitclock=24,frameclock=48
dtoverlay=max98357a

# Disable Bluetooth audio (to avoid conflicts)
dtparam=spi=on
dtparam=i2c_arm=on

# GPU memory (for touchscreen + video)
gpu_mem=256
```

Reboot:
```bash
sudo reboot
```

### 4. Configure ALSA

Check audio devices:
```bash
aplay -l      # Output devices
arecord -l    # Input devices
python3 -m sounddevice  # Python sounddevice
```

Create `~/.asoundrc`:
```bash
cat > ~/.asoundrc <<EOF
pcm.!default {
    type asym
    playback.pcm "speaker"
    capture.pcm "mic"
}

pcm.speaker {
    type dmix
    ipc_key 1024
    slave {
        pcm "hw:0,0"
        rate 48000
        channels 2
        period_time 0
        period_size 1024
        buffer_size 8192
    }
}

pcm.mic {
    type dsnoop
    ipc_key 2048
    slave {
        pcm "hw:0,0"
        rate 48000
        channels 1
    }
}
EOF
```

Test audio:
```bash
# Record 3 seconds
arecord -D mic -f S24_LE -r 48000 -t raw -d 3 /tmp/test.wav

# Play back
aplay -D speaker /tmp/test.wav
```

## 🚀 Deploy MAIstro

### Option 1: Docker Compose

```bash
# Clone repo
git clone https://github.com/your-org/maistro.git
cd maistro

# Build and start
docker-compose up -d --build

# Monitor
docker-compose logs -f backend
docker-compose logs -f frontend

# Open UI
# Browser: http://raspberrypi.local:3000
```

### Option 2: Systemd Services

Create `/etc/systemd/system/maistro-backend.service`:
```ini
[Unit]
Description=MAIstro FastAPI Backend
After=network.target

[Service]
User=pi
WorkingDirectory=/home/pi/maistro
Environment="PATH=/home/pi/maistro/venv/bin"
ExecStart=/home/pi/maistro/venv/bin/uvicorn backend.main:app \
  --host 0.0.0.0 --port 8000 --workers 2
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable maistro-backend
sudo systemctl start maistro-backend
sudo systemctl status maistro-backend
```

## 📊 Performance Tuning

### CPU Governor (Avoid Throttling)

```bash
# Set to performance mode
echo performance | sudo tee /sys/devices/system/cpu/cpu0/cpufreq/scaling_governor

# Make persistent (add to /boot/config.txt):
dtparam=freq=2400  # Max freq for Pi 5 (2.4 GHz)
```

### Real-Time Scheduling

Check max priority:
```bash
ulimit -r
```

If < 99, increase:
```bash
sudo nano /etc/security/limits.conf
# Add: pi   -   rtprio   99
```

### Disable Unnecessary Services

```bash
sudo systemctl disable avahi-daemon
sudo systemctl disable bluetooth
sudo systemctl disable hciuart  # Bluetooth UART
```

### Kernel Parameters

Edit `/etc/sysctl.conf`:
```bash
# Reduce interrupt latency
vm.swappiness=10
kernel.sched_latency_ns=10000000
```

Apply:
```bash
sudo sysctl -p
```

## 🔌 External Accelerator (Edge TPU)

### Install

```bash
# Add Google's repo
echo "deb https://packages.cloud.google.com/apt google-edgetpu-stable main" | \
  sudo tee /etc/apt/sources.list.d/google-edgetpu.list

curl https://packages.cloud.google.com/apt/doc/apt-key.gpg | sudo apt-key add -

# Install runtime
sudo apt update
sudo apt install -y libedgetpu1-std

# Python wrapper
pip install --index-url https://google-coral.github.io/py-repo/ tflite-runtime
```

### Enable in MAIstro

Uncomment in `backend/Dockerfile`:
```dockerfile
# RUN apt-get install -y libedgetpu1-std
```

Update `backend/requirements.txt`:
```
# edgetpu==0.1.2
```

Modify `backend/model.py`:
```python
if edge_tpu_available:
    self.crepe_interpreter = tf.lite.Interpreter(
        'crepe.tflite',
        experimental_delegates=[tf.lite.experimental.load_delegate(
            'libedgetpu.so.1'
        )]
    )
```

## 🧪 Testing

### Audio Pipeline

```bash
# Record live pitch
python3 backend/audio.py

# Check latency
./scripts/latency_test.sh

# Verify I²S connectivity
i2cdetect -y 1
```

### API Health

```bash
curl http://localhost:8000/health

# Upload test sheet
curl -X POST -F "file=@test_sheet.png" \
  http://localhost:8000/upload-sheet

# Start session
curl -X POST -H "Content-Type: application/json" \
  -d '{"tempo": 120}' \
  http://localhost:8000/session/start
```

## 🐛 Troubleshooting

### No Audio Input
```bash
# Check microphone is recognized
arecord -l

# Test ALSA
arecord -D mic -f S16_LE -r 44100 -t wav /tmp/test.wav && aplay /tmp/test.wav

# Check I²S overlay loaded
vcgencmd get_config int | grep i2s
```

### Metronome Stuttering
- Increase CPU governor (performance mode)
- Disable Bluetooth: `systemctl disable bluetooth`
- Check buffer sizes (ALSA config)

### High Latency
- Check CPU temp: `vcgencmd measure_temp`
- Enable Edge TPU (5× speedup)
- Reduce sample rate to 16 kHz
- Increase buffer size (trade-off: more latency)

### Out of Memory
```bash
# Monitor RAM
free -h

# Stop unnecessary services
sudo systemctl stop avahi-daemon

# Increase swap (if using SSD)
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

---

For additional details, see [DEPLOYMENT.md](./DEPLOYMENT.md).

import os
import sys
import yaml
import time
import subprocess
import logging
import threading
import signal

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('agent.log')
    ]
)
logger = logging.getLogger('Agent')

class ServiceWatchdog:
    def __init__(self, config_path="config.yaml"):
        self.config_path = config_path
        self.config = self.load_config()
        self.running = True
        
        self.mediamtx_process = None
        self.ffmpeg_process = None
        
        # Setup signal handlers for graceful shutdown
        signal.signal(signal.SIGINT, self.handle_shutdown)
        signal.signal(signal.SIGTERM, self.handle_shutdown)

    def load_config(self):
        try:
            with open(self.config_path, 'r') as f:
                return yaml.safe_load(f)
        except Exception as e:
            logger.error(f"Failed to load config: {e}")
            sys.exit(1)

    def generate_mediamtx_config(self):
        """Generates a temporary mediamtx.yml based on our config.yaml"""
        stream_name = self.config.get('rtsp', {}).get('path', 'onvif/device_service')
        # Ensure default works for ONVIF requests from Dahua DVRs
        if stream_name == 'screen':
            stream_name = 'onvif/device_service'
        rtsp_config = self.config.get('rtsp', {})
        port = rtsp_config.get('port', 8554)
        
        # We define a basic configuration for MediaMTX using explicitly 0.0.0.0 
        # to avoid Windows IPv6 dual-stack UDP bind crashes.
        mediamtx_yml = f"""
rtspAddress: 0.0.0.0:{port}
paths:
  all_others:
    # Default path settings
"""
        # If authentication is enabled, add it to the path
        username = rtsp_config.get('username')
        password = rtsp_config.get('password')
        if username and password:
            mediamtx_yml += f"""
    publishUser: "{username}"
    publishPass: "{password}"
"""
        
        with open('mediamtx.yml', 'w') as f:
            f.write(mediamtx_yml)
        logger.info("Generated mediamtx.yml configuration")

    def start_mediamtx(self):
        """Starts the MediaMTX subprocess"""
        self.generate_mediamtx_config()
        
        exe_name = 'mediamtx.exe' if os.name == 'nt' else './mediamtx'
        if not os.path.exists(exe_name):
            logger.error(f"MediaMTX binary ({exe_name}) not found. Please run the install script.")
            time.sleep(5)
            return None

        logger.info("Starting MediaMTX...")
        return subprocess.Popen(
            [exe_name],
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )

    def start_ffmpeg(self):
        """Starts the FFmpeg subprocess for screen capture"""
        cap_config = self.config.get('capture', {})
        rtsp_config = self.config.get('rtsp', {})
        
        # Base input settings
        fps = cap_config.get('fps', 15)
        input_format = cap_config.get('input_format', 'ddagrab')
        monitor_index = cap_config.get('monitor_index', 0)
        
        # Output settings
        bitrate = cap_config.get('bitrate_kbps', 4000)
        gop = cap_config.get('gop', 30)
        resolution = cap_config.get('resolution', 'auto')
        
        # Determine the encoder to use (just try the first one for now, or let FFmpeg auto-select if we build a smart probe later. 
        # For this v1, we'll try the first one in the list.
        encoders = cap_config.get('encoders', ['libx264'])
        encoder = encoders[0] if encoders else 'libx264'
        
        # Target RTSP URL
        port = rtsp_config.get('port', 8554)
        path = rtsp_config.get('path', 'screen')
        username = rtsp_config.get('username')
        password = rtsp_config.get('password')
        
        auth_string = f"{username}:{password}@" if username and password else ""
        rtsp_url = f"rtsp://{auth_string}127.0.0.1:{port}/{path}"

        # Construct FFmpeg command
        cmd = [
            'ffmpeg', '-y',
            '-f', input_format,
            '-framerate', str(fps)
        ]
        
        if input_format == 'ddagrab':
            cmd.extend(['-i', 'desktop'])
        elif input_format == 'gdigrab':
            cmd.extend(['-i', 'desktop'])
        elif input_format == 'x11grab':
            cmd.extend(['-i', f':0.{monitor_index}'])
            
        # Add encoder
        cmd.extend([
            '-c:v', encoder,
            '-preset', 'ultrafast',
            '-tune', 'zerolatency',
            '-b:v', f'{bitrate}k',
            '-g', str(gop),
            '-bf', '0', # Disable B-frames for lower latency
            '-pix_fmt', 'yuv420p',
            '-vf', 'scale=1920:1080' # Force standard 1080p for Dahua hardware decoder
        ])
        
        if resolution and resolution != 'auto':
            cmd.extend(['-s', resolution])
            
        # RTSP Output
        cmd.extend([
            '-f', 'rtsp',
            '-rtsp_transport', 'tcp',
            rtsp_url
        ])

        logger.info(f"Starting FFmpeg with encoder {encoder}...")
        
        # We let FFmpeg print its errors to the console so we can see why it crashes
        return subprocess.Popen(
            cmd,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
        )

    def handle_shutdown(self, signum, frame):
        logger.info("Shutdown signal received. Terminating processes...")
        self.running = False
        if self.ffmpeg_process:
            self.ffmpeg_process.terminate()
        if self.mediamtx_process:
            self.mediamtx_process.terminate()
        sys.exit(0)

    def run(self):
        logger.info("Agent started. Monitoring processes...")
        
        while self.running:
            # Check MediaMTX
            if self.mediamtx_process is None or self.mediamtx_process.poll() is not None:
                if self.mediamtx_process is not None:
                    logger.warning("MediaMTX crashed. Restarting...")
                self.mediamtx_process = self.start_mediamtx()
                
            # Check FFmpeg
            if self.ffmpeg_process is None or self.ffmpeg_process.poll() is not None:
                if self.ffmpeg_process is not None:
                    logger.warning("FFmpeg crashed or stopped. Restarting in 5 seconds...")
                    time.sleep(5) # Delay to prevent rapid restart loops if encoder fails immediately
                self.ffmpeg_process = self.start_ffmpeg()
                
            # Sleep before next check
            time.sleep(2)

if __name__ == "__main__":
    agent = ServiceWatchdog()
    agent.run()

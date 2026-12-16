from flask import Flask, render_template_string, jsonify, request, session, redirect, url_for, Response
import yaml
import os
import psutil
import datetime
import urllib.request
import urllib.error
import base64

app = Flask(__name__)
app.secret_key = os.urandom(24)

def load_config():
    try:
        with open("config.yaml", 'r') as f:
            return yaml.safe_load(f)
    except Exception:
        return {}

def check_process(name):
    """Check if a process with the given name is running."""
    for proc in psutil.process_iter(['name']):
        try:
            if name.lower() in proc.info['name'].lower():
                return True
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            pass
    return False

LOGIN_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - Agent Status</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 0; background-color: #121212; color: #ffffff; display: flex; justify-content: center; align-items: center; height: 100vh; }
        .login-box { background-color: #1e1e1e; padding: 40px; border-radius: 8px; box-shadow: 0 4px 15px rgba(0,0,0,0.5); width: 100%; max-width: 350px; }
        h2 { text-align: center; margin-top: 0; margin-bottom: 30px; font-weight: 500; }
        .form-group { margin-bottom: 20px; }
        label { display: block; margin-bottom: 8px; color: #aaa; font-size: 14px; }
        input[type="text"], input[type="password"] { width: 100%; padding: 12px; border: 1px solid #333; border-radius: 4px; background-color: #2c2c2c; color: white; box-sizing: border-box; }
        input[type="text"]:focus, input[type="password"]:focus { outline: none; border-color: #bb86fc; }
        button { width: 100%; padding: 12px; background-color: #bb86fc; color: #000; border: none; border-radius: 4px; font-weight: bold; cursor: pointer; font-size: 16px; margin-top: 10px; transition: background-color 0.2s; }
        button:hover { background-color: #9d50fb; }
        .error { color: #cf6679; margin-bottom: 20px; text-align: center; font-size: 14px; background: rgba(207, 102, 121, 0.1); padding: 10px; border-radius: 4px;}
    </style>
</head>
<body>
    <div class="login-box">
        <h2>Agent Login</h2>
        {% if error %}<div class="error">{{ error }}</div>{% endif %}
        <form method="POST" action="/login">
            <div class="form-group">
                <label>Username</label>
                <input type="text" name="username" required autofocus autocomplete="off">
            </div>
            <div class="form-group">
                <label>Password</label>
                <input type="password" name="password" required autocomplete="off">
            </div>
            <button type="submit">Sign In</button>
        </form>
    </div>
</body>
</html>
"""

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Agent Status - PC Screen-to-NVR</title>
    <style>
        body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background-color: #121212; color: #ffffff; }
        .container { max-width: 900px; margin: 0 auto; background-color: #1e1e1e; padding: 20px; border-radius: 8px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
        .header { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #333; padding-bottom: 15px; margin-bottom: 20px; }
        h1 { margin: 0; font-size: 24px; font-weight: 500; }
        .logout-btn { background-color: #333; color: white; text-decoration: none; padding: 8px 16px; border-radius: 4px; font-size: 14px; transition: background-color 0.2s; }
        .logout-btn:hover { background-color: #cf6679; }
        .status-card { display: flex; justify-content: space-between; align-items: center; background-color: #2c2c2c; padding: 15px; border-radius: 6px; margin-bottom: 15px; }
        .status-indicator { font-weight: bold; padding: 5px 10px; border-radius: 4px; font-size: 12px; }
        .online { background-color: #2e7d32; color: white; }
        .offline { background-color: #c62828; color: white; }
        .video-container { background-color: #000; border-radius: 6px; overflow: hidden; margin-bottom: 20px; position: relative; width: 100%; aspect-ratio: 16/9; display: flex; justify-content: center; align-items: center; border: 1px solid #333; }
        video { width: 100%; height: 100%; object-fit: contain; }
        .video-overlay { position: absolute; top: 15px; left: 15px; background: rgba(0,0,0,0.7); padding: 5px 10px; border-radius: 4px; font-size: 12px; color: #00ff00; font-weight: bold; z-index: 10; border: 1px solid #00ff00; }
        .config-section { background-color: #2c2c2c; padding: 15px; border-radius: 6px; }
        .config-item { margin-bottom: 10px; font-size: 14px; }
        .config-key { font-weight: bold; color: #bb86fc; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>PC Screen-to-NVR Status</h1>
            <a href="/logout" class="logout-btn">Sign Out</a>
        </div>
        
        <div class="video-container">
            <div class="video-overlay">● LIVE PREVIEW</div>
            <video id="videoElement" autoplay playsinline muted controls></video>
        </div>
        
        <div style="display: flex; gap: 15px; margin-bottom: 15px; flex-wrap: wrap;">
            <div class="status-card" style="flex: 1; min-width: 250px; margin-bottom: 0;">
                <div>
                    <h3 style="margin:0 0 5px 0; font-size: 16px;">Agent Service</h3>
                    <p style="margin:0; font-size: 12px; color: #aaa;">{{ time }}</p>
                </div>
                <span class="status-indicator online">RUNNING</span>
            </div>
            <div class="status-card" style="flex: 1; min-width: 250px; margin-bottom: 0;">
                <div>
                    <h3 style="margin:0 0 5px 0; font-size: 16px;">MediaMTX</h3>
                    <p style="margin:0; font-size: 12px; color: #aaa;">RTSP / WebRTC Server</p>
                </div>
                {% if mediamtx_running %}
                    <span class="status-indicator online">ONLINE</span>
                {% else %}
                    <span class="status-indicator offline">OFFLINE</span>
                {% endif %}
            </div>
            <div class="status-card" style="flex: 1; min-width: 250px; margin-bottom: 0;">
                <div>
                    <h3 style="margin:0 0 5px 0; font-size: 16px;">FFmpeg</h3>
                    <p style="margin:0; font-size: 12px; color: #aaa;">Screen Capture</p>
                </div>
                {% if ffmpeg_running %}
                    <span class="status-indicator online">ONLINE</span>
                {% else %}
                    <span class="status-indicator offline">OFFLINE</span>
                {% endif %}
            </div>
        </div>

        <div class="config-section">
            <h3 style="margin-top:0; font-size: 16px;">Stream Configuration</h3>
            <div class="config-item"><span class="config-key">RTSP URL for NVR:</span> 
                rtsp://{% if config.get('rtsp', {}).get('username') %}{{ config.get('rtsp', {}).get('username') }}:***@{% endif %}&lt;YOUR_PC_IP&gt;:{{ config.get('rtsp', {}).get('port', '8554') }}/{{ config.get('rtsp', {}).get('path', 'screen') }}
            </div>
            <div class="config-item"><span class="config-key">Target FPS:</span> {{ config.get('capture', {}).get('fps', '15') }} &nbsp;|&nbsp; <span class="config-key">Target Bitrate:</span> {{ config.get('capture', {}).get('bitrate_kbps', '4000') }} kbps</div>
        </div>
    </div>

    <script>
        async function startWebRTC() {
            const video = document.getElementById('videoElement');
            const pc = new RTCPeerConnection();
            
            const stream = new MediaStream();
            video.srcObject = stream;
            pc.ontrack = (event) => {
                stream.addTrack(event.track);
            };
            
            pc.addTransceiver('video', {direction: 'recvonly'});
            pc.addTransceiver('audio', {direction: 'recvonly'});
            
            const offer = await pc.createOffer();
            await pc.setLocalDescription(offer);
            
            try {
                const response = await fetch('/api/whep', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/sdp' },
                    body: offer.sdp
                });
                
                if (response.ok) {
                    const answerSdp = await response.text();
                    await pc.setRemoteDescription({ type: 'answer', sdp: answerSdp });
                } else {
                    console.error('WHEP connection failed:', response.statusText);
                }
            } catch (err) {
                console.error('Error fetching WHEP:', err);
            }
        }
        
        document.addEventListener('DOMContentLoaded', startWebRTC);
    </script>
</body>
</html>
"""

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        config = load_config()
        expected_user = config.get('rtsp', {}).get('username', 'admin')
        expected_pass = config.get('rtsp', {}).get('password', 'adminpassword')
        
        if username == expected_user and password == expected_pass:
            session['logged_in'] = True
            return redirect(url_for('index'))
        else:
            return render_template_string(LOGIN_TEMPLATE, error="Invalid username or password")
            
    return render_template_string(LOGIN_TEMPLATE)

@app.route('/logout')
def logout():
    session.pop('logged_in', None)
    return redirect(url_for('login'))

@app.route('/')
def index():
    if not session.get('logged_in'):
        return redirect(url_for('login'))
        
    config = load_config()
    mediamtx_running = check_process('mediamtx')
    ffmpeg_running = check_process('ffmpeg')
    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    return render_template_string(
        HTML_TEMPLATE, 
        config=config, 
        mediamtx_running=mediamtx_running, 
        ffmpeg_running=ffmpeg_running,
        time=current_time
    )

@app.route('/api/whep', methods=['POST'])
def whep_proxy():
    if not session.get('logged_in'):
        return "Unauthorized", 401
        
    config = load_config()
    user = config.get('rtsp', {}).get('username')
    pwd = config.get('rtsp', {}).get('password')
    path = config.get('rtsp', {}).get('path', 'screen')
    
    req = urllib.request.Request(f"http://127.0.0.1:8889/{path}/whep", data=request.data)
    req.add_header('Content-Type', 'application/sdp')
    if user and pwd:
        auth_str = f"{user}:{pwd}"
        auth_bytes = base64.b64encode(auth_str.encode('utf-8')).decode('utf-8')
        req.add_header('Authorization', f'Basic {auth_bytes}')
    
    try:
        response = urllib.request.urlopen(req, timeout=5)
        return Response(response.read(), status=response.getcode(), content_type='application/sdp')
    except urllib.error.HTTPError as e:
        return Response(e.read(), status=e.code, content_type='application/sdp')
    except Exception as e:
        return str(e), 500

@app.route('/api/status')
def api_status():
    cpu = psutil.cpu_percent()
    mem = psutil.virtual_memory().percent
    return jsonify({
        "agent": "running",
        "mediamtx": check_process('mediamtx'),
        "ffmpeg": check_process('ffmpeg'),
        "time": datetime.datetime.now().isoformat()
    })

@app.route('/onvif/device_service', methods=['POST', 'GET'])
@app.route('/onvif/media_service', methods=['POST', 'GET'])
def onvif_mock():
    xml_data = request.data.decode('utf-8', errors='ignore')
    print(f"\\n--- ONVIF REQUEST TO {request.path} ---")
    print(xml_data)
    print("--------------------------------------\\n")
    host_ip = request.host.split(':')[0]
    
    if 'GetSystemDateAndTime' in xml_data:
        response = f"""<?xml version="1.0" encoding="utf-8"?>
<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://www.w3.org/2003/05/soap-envelope" xmlns:tt="http://www.onvif.org/ver10/schema" xmlns:tds="http://www.onvif.org/ver10/device/wsdl">
  <SOAP-ENV:Body>
    <tds:GetSystemDateAndTimeResponse>
      <tds:SystemDateAndTime>
        <tt:DateTimeType>NTP</tt:DateTimeType>
        <tt:DaylightSavings>false</tt:DaylightSavings>
        <tt:UTCDateTime>
          <tt:Time><tt:Hour>12</tt:Hour><tt:Minute>0</tt:Minute><tt:Second>0</tt:Second></tt:Time>
          <tt:Date><tt:Year>2026</tt:Year><tt:Month>1</tt:Month><tt:Day>1</tt:Day></tt:Date>
        </tt:UTCDateTime>
      </tds:SystemDateAndTime>
    </tds:GetSystemDateAndTimeResponse>
  </SOAP-ENV:Body>
</SOAP-ENV:Envelope>"""
    elif 'GetServices' in xml_data or 'GetCapabilities' in xml_data:
        config = load_config()
        port = config.get('onvif', {}).get('port', 8080)
        response = f"""<?xml version="1.0" encoding="utf-8"?>
<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://www.w3.org/2003/05/soap-envelope" xmlns:tds="http://www.onvif.org/ver10/device/wsdl">
  <SOAP-ENV:Body>
    <tds:GetServicesResponse>
      <tds:Service>
        <tds:Namespace>http://www.onvif.org/ver10/media/wsdl</tds:Namespace>
        <tds:XAddr>http://{host_ip}:{port}/onvif/media_service</tds:XAddr>
        <tds:Version><tds:Major>1</tds:Major><tds:Minor>0</tds:Minor></tds:Version>
      </tds:Service>
    </tds:GetServicesResponse>
  </SOAP-ENV:Body>
</SOAP-ENV:Envelope>"""
    elif 'GetProfiles' in xml_data:
        response = f"""<?xml version="1.0" encoding="utf-8"?>
<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://www.w3.org/2003/05/soap-envelope" xmlns:trt="http://www.onvif.org/ver10/media/wsdl" xmlns:tt="http://www.onvif.org/ver10/schema">
  <SOAP-ENV:Body>
    <trt:GetProfilesResponse>
      <trt:Profiles token="Profile_1" fixed="true">
        <tt:Name>MainProfile</tt:Name>
        <tt:VideoSourceConfiguration token="VideoSource_1">
          <tt:Name>VideoSource_1</tt:Name>
          <tt:UseCount>1</tt:UseCount>
          <tt:SourceToken>VideoSourceToken</tt:SourceToken>
          <tt:Bounds x="0" y="0" width="1920" height="1080"></tt:Bounds>
        </tt:VideoSourceConfiguration>
        <tt:VideoEncoderConfiguration token="VideoEncoder_1">
          <tt:Name>VideoEncoder_1</tt:Name>
          <tt:UseCount>1</tt:UseCount>
          <tt:Encoding>H264</tt:Encoding>
          <tt:Resolution><tt:Width>1920</tt:Width><tt:Height>1080</tt:Height></tt:Resolution>
          <tt:Quality>5</tt:Quality>
        </tt:VideoEncoderConfiguration>
      </trt:Profiles>
      <trt:Profiles token="Profile_2" fixed="true">
        <tt:Name>SubProfile</tt:Name>
        <tt:VideoSourceConfiguration token="VideoSource_2">
          <tt:Name>VideoSource_2</tt:Name>
          <tt:UseCount>1</tt:UseCount>
          <tt:SourceToken>VideoSourceToken</tt:SourceToken>
          <tt:Bounds x="0" y="0" width="640" height="480"></tt:Bounds>
        </tt:VideoSourceConfiguration>
        <tt:VideoEncoderConfiguration token="VideoEncoder_2">
          <tt:Name>VideoEncoder_2</tt:Name>
          <tt:UseCount>1</tt:UseCount>
          <tt:Encoding>H264</tt:Encoding>
          <tt:Resolution><tt:Width>640</tt:Width><tt:Height>480</tt:Height></tt:Resolution>
          <tt:Quality>3</tt:Quality>
        </tt:VideoEncoderConfiguration>
      </trt:Profiles>
    </trt:GetProfilesResponse>
  </SOAP-ENV:Body>
</SOAP-ENV:Envelope>"""
    elif 'GetStreamUri' in xml_data:
        config = load_config()
        user = config.get('rtsp', {}).get('username', '')
        pwd = config.get('rtsp', {}).get('password', '')
        auth_str = f"{user}:{pwd}@" if user and pwd else ""
        
        rtsp_port = config.get('rtsp', {}).get('port', 8554)
        response = f"""<?xml version="1.0" encoding="utf-8"?>
<SOAP-ENV:Envelope xmlns:SOAP-ENV="http://www.w3.org/2003/05/soap-envelope" xmlns:trt="http://www.onvif.org/ver10/media/wsdl" xmlns:tt="http://www.onvif.org/ver10/schema">
  <SOAP-ENV:Body>
    <trt:GetStreamUriResponse>
      <trt:MediaUri>
        <tt:Uri>rtsp://{auth_str}{host_ip}:{rtsp_port}/screen</tt:Uri>
        <tt:InvalidAfterConnect>false</tt:InvalidAfterConnect>
        <tt:InvalidAfterReboot>false</tt:InvalidAfterReboot>
        <tt:Timeout>PT10S</tt:Timeout>
      </trt:MediaUri>
    </trt:GetStreamUriResponse>
  </SOAP-ENV:Body>
</SOAP-ENV:Envelope>"""
    else:
        response = ""
        
    return response, 200, {'Content-Type': 'application/soap+xml; charset=utf-8'}

if __name__ == '__main__':
    config = load_config()
    onvif_port = config.get('onvif', {}).get('port', 8080)
    try:
        from waitress import serve
        print(f"Status/ONVIF Server running on port {onvif_port} (Production WSGI)")
        serve(app, host='0.0.0.0', port=onvif_port, _quiet=True)
    except ImportError:
        import logging
        log = logging.getLogger('werkzeug')
        log.setLevel(logging.ERROR)
        app.run(host='0.0.0.0', port=onvif_port, debug=False)

#!/usr/bin/env python3
"""
Ultra-simple mobile prompt server - NO dependencies needed!
Uses only Python standard library
"""
import json
import subprocess
import os
from datetime import datetime
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import parse_qs, urlparse

# Configuration
PROJECTS_DIR = Path.home() / "projects"
RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

PROJECTS = {
    "diaperstops": str(PROJECTS_DIR / "diaperstops.com"),
    "reno-app": str(PROJECTS_DIR / "reno-app"),
    "ClimateWardrobe": str(PROJECTS_DIR / "ClimateWardrobe"),
    "translator": str(PROJECTS_DIR / "translator"),
    "android-app": str(PROJECTS_DIR / "android-app-template"),
}

HTML = """<!DOCTYPE html>
<html><head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Mobile Prompt</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',sans-serif;padding:20px;background:#f5f5f5}
.container{max-width:600px;margin:0 auto}
h1{font-size:24px;margin-bottom:20px}
.form-group{margin-bottom:15px}
label{display:block;font-weight:600;margin-bottom:5px;font-size:14px}
select,textarea,button{width:100%;padding:12px;border:2px solid #ddd;border-radius:8px;font-size:16px;font-family:inherit}
textarea{min-height:120px;resize:vertical}
button{background:#007AFF;color:white;border:none;font-weight:600;cursor:pointer;margin-top:10px}
button:active{background:#0051D5}
.result{margin-top:20px;padding:15px;border-radius:8px;background:white;border:2px solid #ddd}
.result.success{border-color:#34C759;background:#E8F5E9}
.result.error{border-color:#FF3B30;background:#FFEBEE}
.result h3{margin-bottom:10px;font-size:16px}
.result pre{background:rgba(0,0,0,0.05);padding:10px;border-radius:4px;overflow-x:auto;font-size:12px;white-space:pre-wrap}
.task-item{background:white;padding:12px;margin-bottom:10px;border-radius:8px;border:1px solid #ddd}
.task-item h4{font-size:14px;margin-bottom:5px}
.task-item p{font-size:12px;color:#666}
.badge{display:inline-block;padding:2px 8px;border-radius:4px;font-size:11px;font-weight:600}
.badge.running{background:#FFF3CD;color:#856404}
.badge.success{background:#D4EDDA;color:#155724}
.badge.error{background:#F8D7DA;color:#721C24}
</style>
</head><body>
<div class="container">
<h1>🤖 Mobile Prompt</h1>
<form id="f">
<div class="form-group">
<label>Project</label>
<select id="p" required>
<option value="">Select project...</option>
<option value="diaperstops">Diaper Stops</option>
<option value="reno-app">Reno App</option>
<option value="ClimateWardrobe">Climate Wardrobe</option>
<option value="translator">Translator</option>
<option value="android-app">Android App</option>
</select>
</div>
<div class="form-group">
<label>Prompt</label>
<textarea id="t" placeholder="What do you want to build?" required></textarea>
</div>
<button type="submit" id="b">🚀 Execute</button>
</form>
<div id="r"></div>
<div style="margin-top:20px"><h3>Recent Tasks</h3><div id="tasks"></div></div>
</div>
<script>
const f=document.getElementById('f'),b=document.getElementById('b'),r=document.getElementById('r'),tasks=document.getElementById('tasks');
f.addEventListener('submit',async(e)=>{
e.preventDefault();
const p=document.getElementById('p').value,t=document.getElementById('t').value;
b.disabled=true;b.textContent='⏳ Executing...';r.innerHTML='';
try{
const res=await fetch('/execute',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({project:p,prompt:t})});
const data=await res.json();
if(data.success){
r.innerHTML=`<div class="result success"><h3>✅ Task Started</h3><p><strong>Task ID:</strong> ${data.task_id}</p><p><strong>Project:</strong> ${p}</p></div>`;
}else{
r.innerHTML=`<div class="result error"><h3>❌ Error</h3><pre>${data.error}</pre></div>`;
}
loadTasks();
}catch(error){
r.innerHTML=`<div class="result error"><h3>❌ Error</h3><pre>${error.message}</pre></div>`;
}finally{
b.disabled=false;b.textContent='🚀 Execute';
}
});
async function loadTasks(){
try{
const res=await fetch('/tasks');
const data=await res.json();
if(data.tasks.length===0){
tasks.innerHTML='<p style="color:#666">No tasks yet</p>';
return;
}
tasks.innerHTML=data.tasks.map(task=>`
<div class="task-item">
<h4><span class="badge ${task.status}">${task.status}</span> ${task.project}</h4>
<p>${task.prompt.substring(0,100)}${task.prompt.length>100?'...':''}</p>
<p style="font-size:11px;color:#999">${task.timestamp}</p>
</div>
`).join('');
}catch(error){console.error('Failed to load tasks:',error);}
}
loadTasks();
setInterval(loadTasks,5000);
</script>
</body></html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(HTML.encode())
        elif self.path == '/tasks':
            tasks = []
            for task_file in sorted(RESULTS_DIR.glob('*.json'), reverse=True)[:10]:
                try:
                    tasks.append(json.loads(task_file.read_text()))
                except:
                    pass
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'tasks': tasks}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_POST(self):
        if self.path == '/execute':
            content_length = int(self.headers['Content-Length'])
            post_data = self.rfile.read(content_length)
            data = json.loads(post_data.decode())
            
            project = data.get('project')
            prompt = data.get('prompt')
            
            if not project or not prompt or project not in PROJECTS:
                self.send_response(400)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'success': False, 'error': 'Invalid request'}).encode())
                return
            
            # Create task
            task_id = f"{project}-{int(datetime.now().timestamp() * 1000)}"
            task_file = RESULTS_DIR / f"{task_id}.json"
            
            task_data = {
                'task_id': task_id,
                'project': project,
                'prompt': prompt,
                'status': 'success',
                'timestamp': datetime.now().isoformat(),
                'project_dir': PROJECTS[project],
                'output': f'Prompt received: {prompt}\n\nIntegrate with your agent here!'
            }
            
            task_file.write_text(json.dumps(task_data, indent=2))
            
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'success': True, 'task_id': task_id}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {format % args}")

if __name__ == '__main__':
    print("🚀 Mobile Prompt Server Starting...")
    print(f"📁 Projects directory: {PROJECTS_DIR}")
    print(f"💾 Results directory: {RESULTS_DIR}")
    print("")
    print("Available projects:")
    for key, path in PROJECTS.items():
        exists = "✅" if Path(path).exists() else "❌"
        print(f"  {exists} {key}: {path}")
    print("")
    print("🌐 Server starting on http://0.0.0.0:5000")
    print("📱 Access from your phone using your machine's IP address")
    print("")
    print("To find your IP:")
    print("  hostname -I")
    print("  or: ip addr show | grep 'inet '")
    print("")
    
    server = HTTPServer(('0.0.0.0', 5000), Handler)
    print("✅ Server running! Press Ctrl+C to stop")
    print("")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n👋 Server stopped")

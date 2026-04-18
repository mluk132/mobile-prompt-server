#!/usr/bin/env python3
"""
Simple mobile prompt server - accepts prompts from your phone
No cloud services needed - runs locally
"""
import json
import subprocess
import os
from datetime import datetime
from pathlib import Path
from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# Configuration
PROJECTS_DIR = Path.home() / "projects"
RESULTS_DIR = Path(__file__).parent / "results"
RESULTS_DIR.mkdir(exist_ok=True)

# Projects configuration
PROJECTS = {
    "diaperstops": str(PROJECTS_DIR / "diaperstops.com"),
    "reno-app": str(PROJECTS_DIR / "reno-app"),
    "ClimateWardrobe": str(PROJECTS_DIR / "ClimateWardrobe"),
    "translator": str(PROJECTS_DIR / "translator"),
    "android-app": str(PROJECTS_DIR / "android-app-template"),
}

# Mobile-friendly HTML
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Mobile Prompt</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            padding: 20px;
            background: #f5f5f5;
        }
        .container { max-width: 600px; margin: 0 auto; }
        h1 { font-size: 24px; margin-bottom: 20px; }
        .form-group { margin-bottom: 15px; }
        label {
            display: block;
            font-weight: 600;
            margin-bottom: 5px;
            font-size: 14px;
        }
        select, textarea, button {
            width: 100%;
            padding: 12px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            font-family: inherit;
        }
        textarea {
            min-height: 120px;
            resize: vertical;
        }
        button {
            background: #007AFF;
            color: white;
            border: none;
            font-weight: 600;
            cursor: pointer;
            margin-top: 10px;
        }
        button:active { background: #0051D5; }
        button:disabled {
            background: #ccc;
            cursor: not-allowed;
        }
        .result {
            margin-top: 20px;
            padding: 15px;
            border-radius: 8px;
            background: white;
            border: 2px solid #ddd;
        }
        .result.success { border-color: #34C759; background: #E8F5E9; }
        .result.error { border-color: #FF3B30; background: #FFEBEE; }
        .result h3 { margin-bottom: 10px; font-size: 16px; }
        .result pre {
            background: rgba(0,0,0,0.05);
            padding: 10px;
            border-radius: 4px;
            overflow-x: auto;
            font-size: 12px;
            white-space: pre-wrap;
        }
        .status { margin-top: 20px; }
        .task-item {
            background: white;
            padding: 12px;
            margin-bottom: 10px;
            border-radius: 8px;
            border: 1px solid #ddd;
        }
        .task-item h4 { font-size: 14px; margin-bottom: 5px; }
        .task-item p { font-size: 12px; color: #666; }
        .badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 600;
        }
        .badge.running { background: #FFF3CD; color: #856404; }
        .badge.success { background: #D4EDDA; color: #155724; }
        .badge.error { background: #F8D7DA; color: #721C24; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 Mobile Prompt</h1>
        
        <form id="promptForm">
            <div class="form-group">
                <label>Project</label>
                <select id="project" required>
                    <option value="">Select project...</option>
                    {% for key, name in projects.items() %}
                    <option value="{{ key }}">{{ name }}</option>
                    {% endfor %}
                </select>
            </div>
            
            <div class="form-group">
                <label>Prompt</label>
                <textarea id="prompt" placeholder="What do you want to build?" required></textarea>
            </div>
            
            <button type="submit" id="submitBtn">🚀 Execute</button>
        </form>
        
        <div id="result"></div>
        
        <div class="status">
            <h3>Recent Tasks</h3>
            <div id="tasks"></div>
        </div>
    </div>
    
    <script>
        const form = document.getElementById('promptForm');
        const submitBtn = document.getElementById('submitBtn');
        const resultDiv = document.getElementById('result');
        const tasksDiv = document.getElementById('tasks');
        
        form.addEventListener('submit', async (e) => {
            e.preventDefault();
            
            const project = document.getElementById('project').value;
            const prompt = document.getElementById('prompt').value;
            
            submitBtn.disabled = true;
            submitBtn.textContent = '⏳ Executing...';
            resultDiv.innerHTML = '';
            
            try {
                const response = await fetch('/execute', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ project, prompt })
                });
                
                const data = await response.json();
                
                if (data.success) {
                    resultDiv.innerHTML = `
                        <div class="result success">
                            <h3>✅ Task Started</h3>
                            <p><strong>Task ID:</strong> ${data.task_id}</p>
                            <p><strong>Project:</strong> ${project}</p>
                        </div>
                    `;
                } else {
                    resultDiv.innerHTML = `
                        <div class="result error">
                            <h3>❌ Error</h3>
                            <pre>${data.error}</pre>
                        </div>
                    `;
                }
                
                loadTasks();
            } catch (error) {
                resultDiv.innerHTML = `
                    <div class="result error">
                        <h3>❌ Error</h3>
                        <pre>${error.message}</pre>
                    </div>
                `;
            } finally {
                submitBtn.disabled = false;
                submitBtn.textContent = '🚀 Execute';
            }
        });
        
        async function loadTasks() {
            try {
                const response = await fetch('/tasks');
                const data = await response.json();
                
                if (data.tasks.length === 0) {
                    tasksDiv.innerHTML = '<p style="color: #666;">No tasks yet</p>';
                    return;
                }
                
                tasksDiv.innerHTML = data.tasks.map(task => `
                    <div class="task-item">
                        <h4>
                            <span class="badge ${task.status}">${task.status}</span>
                            ${task.project}
                        </h4>
                        <p>${task.prompt.substring(0, 100)}${task.prompt.length > 100 ? '...' : ''}</p>
                        <p style="font-size: 11px; color: #999;">${task.timestamp}</p>
                    </div>
                `).join('');
            } catch (error) {
                console.error('Failed to load tasks:', error);
            }
        }
        
        // Load tasks on page load
        loadTasks();
        
        // Refresh tasks every 5 seconds
        setInterval(loadTasks, 5000);
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    """Serve mobile UI"""
    project_names = {
        "diaperstops": "Diaper Stops",
        "reno-app": "Reno App",
        "ClimateWardrobe": "Climate Wardrobe",
        "translator": "Translator",
        "android-app": "Android App",
    }
    return render_template_string(HTML_TEMPLATE, projects=project_names)

@app.route('/execute', methods=['POST'])
def execute():
    """Execute a prompt"""
    data = request.json
    project = data.get('project')
    prompt = data.get('prompt')
    
    if not project or not prompt:
        return jsonify({'success': False, 'error': 'Project and prompt required'}), 400
    
    if project not in PROJECTS:
        return jsonify({'success': False, 'error': f'Unknown project: {project}'}), 400
    
    # Create task
    task_id = f"{project}-{int(datetime.now().timestamp() * 1000)}"
    task_file = RESULTS_DIR / f"{task_id}.json"
    
    task_data = {
        'task_id': task_id,
        'project': project,
        'prompt': prompt,
        'status': 'running',
        'timestamp': datetime.now().isoformat(),
        'project_dir': PROJECTS[project]
    }
    
    task_file.write_text(json.dumps(task_data, indent=2))
    
    # Execute in background
    project_dir = PROJECTS[project]
    
    # Create a simple execution script
    script = f"""#!/bin/bash
cd {project_dir}
echo "Project: {project}"
echo "Prompt: {prompt}"
echo "Directory: {project_dir}"
echo ""
echo "This is where your agent would execute the prompt."
echo "Integrate with Kiro, LangChain, or your custom agent here."
"""
    
    try:
        result = subprocess.run(
            ['bash', '-c', script],
            capture_output=True,
            text=True,
            timeout=300
        )
        
        task_data['status'] = 'success' if result.returncode == 0 else 'error'
        task_data['output'] = result.stdout
        task_data['error'] = result.stderr
        task_data['completed_at'] = datetime.now().isoformat()
        
        task_file.write_text(json.dumps(task_data, indent=2))
        
    except Exception as e:
        task_data['status'] = 'error'
        task_data['error'] = str(e)
        task_file.write_text(json.dumps(task_data, indent=2))
    
    return jsonify({'success': True, 'task_id': task_id})

@app.route('/tasks', methods=['GET'])
def get_tasks():
    """Get recent tasks"""
    tasks = []
    
    for task_file in sorted(RESULTS_DIR.glob('*.json'), reverse=True)[:10]:
        try:
            task_data = json.loads(task_file.read_text())
            tasks.append(task_data)
        except:
            pass
    
    return jsonify({'tasks': tasks})

@app.route('/task/<task_id>', methods=['GET'])
def get_task(task_id):
    """Get task details"""
    task_file = RESULTS_DIR / f"{task_id}.json"
    
    if not task_file.exists():
        return jsonify({'error': 'Task not found'}), 404
    
    task_data = json.loads(task_file.read_text())
    return jsonify(task_data)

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
    
    app.run(host='0.0.0.0', port=5000, debug=True)

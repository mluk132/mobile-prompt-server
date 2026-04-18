# Mobile Prompt Server

Accept prompts from your phone RIGHT NOW - no cloud setup needed!

## 🚀 Quick Start (2 minutes)

### 1. Install Dependencies
```bash
cd ~/projects/mobile-prompt-server
pip install -r requirements.txt
```

### 2. Start Server
```bash
python server.py
```

### 3. Get Your IP Address
```bash
# On Linux/Mac
hostname -I | awk '{print $1}'

# Or
ip addr show | grep "inet " | grep -v 127.0.0.1
```

### 4. Access from Phone
Open your phone browser and go to:
```
http://YOUR_IP_ADDRESS:5000
```

Example: `http://192.168.1.100:5000`

## 📱 Usage

1. Open the URL on your phone
2. Select a project
3. Enter your prompt
4. Hit Execute
5. See results!

## 🔧 Configuration

Edit `server.py` to change projects:

```python
PROJECTS = {
    "my-project": "/path/to/my/project",
}
```

## 🤖 Agent Integration

The server creates a simple execution environment. To integrate with your agent:

### Option 1: Kiro
Edit the script in `server.py`:
```python
script = f"""#!/bin/bash
cd {project_dir}
kiro execute "{prompt}"
"""
```

### Option 2: API
```python
script = f"""#!/bin/bash
curl -X POST http://localhost:8000/execute \\
  -H "Content-Type: application/json" \\
  -d '{{"prompt": "{prompt}"}}'
"""
```

### Option 3: Python Script
```python
script = f"""#!/bin/bash
cd {project_dir}
python agent.py --prompt "{prompt}"
"""
```

## 💰 Cost Estimate

**FREE!** 🎉

- No cloud services
- Runs on your local machine
- No API costs
- No hosting fees

Only costs:
- Your electricity (negligible)
- Your internet (you already have it)

## 🔒 Security

- Only accessible on your local network
- No external services
- No data leaves your machine

To make it accessible from outside your network:
1. Set up port forwarding on your router (port 5000)
2. Use a dynamic DNS service (free)
3. Or use ngrok for temporary access

## 🌐 Make It Public (Optional)

### Using ngrok (Free)
```bash
# Install ngrok
brew install ngrok  # Mac
# or download from ngrok.com

# Start ngrok
ngrok http 5000

# Use the https URL on your phone from anywhere!
```

## 📊 Features

- ✅ Mobile-optimized UI
- ✅ Project selection
- ✅ Prompt input
- ✅ Task tracking
- ✅ Recent tasks list
- ✅ Real-time status
- ✅ No cloud needed
- ✅ 100% free

## 🎯 Next Steps

1. Start the server
2. Access from your phone
3. Try a prompt
4. Integrate with your agent
5. Enjoy!

## 🐛 Troubleshooting

**Can't access from phone?**
- Make sure phone and computer are on same WiFi
- Check firewall isn't blocking port 5000
- Try `http://YOUR_IP:5000` not `localhost`

**Server won't start?**
- Install dependencies: `pip install -r requirements.txt`
- Check port 5000 isn't in use: `lsof -i :5000`

**Projects not found?**
- Edit `PROJECTS` dict in `server.py`
- Use absolute paths
- Check directories exist

## 💡 Tips

- Bookmark the URL on your phone's home screen
- Use descriptive prompts
- Check recent tasks to see history
- Integrate with your actual agent for real execution

---

**Cost**: FREE  
**Setup Time**: 2 minutes  
**Cloud Required**: NO  
**Status**: Ready to use NOW!

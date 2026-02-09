# 🚀 ONE-CLICK QUICKSTART

## The Fastest Way to Get Your Organization GenAI Rebate Assistant Running

Get the application up and running in **less than 5 minutes** using the automated startup script!

---

## ⚡ Super Quick (5 minutes)

### Step 1: One Command to Start
```bash
./start.sh
```

That's it! The script handles everything:
- ✅ Activates virtual environment
- ✅ Loads environment configuration
- ✅ Validates setup
- ✅ Runs diagnostics
- ✅ Starts the application

### Step 2: Open Browser
```
http://localhost:8000
```

**Done!** 🎉

---

## 📋 Prerequisites (First Time Only)

Before running `./start.sh`, ensure you have:

### 1. Python & Virtual Environment
```bash
# Check Python version
python --version  # Should be 3.11 or higher

# Virtual environment should exist at .venv/
ls -la .venv/
```

If `.venv/` doesn't exist, create it:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Environment Configuration File
Create a `.env` file in the project root:

```bash
# Copy from template
cp env.template .env

# Edit .env with your Databricks credentials
nano .env
```

**Required variables in .env:**
```bash
GENIE_SPACE_ID=your-genie-space-id
DATABRICKS_HOST=https://your-databricks-host.azuredatabricks.net/
DATABRICKS_TOKEN=dapi...your-token...
VECTOR_SEARCH_NAME=your.vector.search.index.name
```

**Optional variables:**
```bash
DEBUG_MODE=true         # Enable debug logging (default: false)
PORT=8000              # Server port (default: 8000)
```

---

## 🎯 What `./start.sh` Does

### 1. Activates Virtual Environment
```
📦 Activating virtual environment...
✓ Virtual environment activated
```

### 2. Loads Configuration
```
📄 Loading .env file...
✓ .env loaded
```

### 3. Validates Environment Variables
```
🔐 Checking environment variables...
   ✓ DEBUG_MODE: false
   ✓ PORT: 8000
```

### 4. Runs Diagnostics
```
🔍 Running diagnostics...
[Diagnostic checks...]
```

The diagnostics verify:
- ✅ Required modules are installed
- ✅ Environment variables are set
- ✅ Port is available
- ✅ Databricks connection works
- ✅ Genie Space is accessible

### 5. Starts the Application
```
🌐 Starting application...
   Open browser: http://localhost:8000
   Press Ctrl+C to stop
```

---

## 🚀 Running the Application

### Standard Start
```bash
./start.sh
```

### With Custom Environment Variables
```bash
# Override .env file
export DEBUG_MODE=true
export PORT=8001
./start.sh
```

### From Different Directory
```bash
# Run from anywhere
cd /path/to/cvs_POC_original_code
./start.sh
```

### On Windows (Git Bash / WSL)
```bash
bash start.sh
```

---

## 🌐 Access the Application

Once started, open your browser:

```
http://localhost:8000
```

You should see:
- ✅ Your Organization GenAI Rebate Assistant interface
- ✅ Chat input field
- ✅ Settings menu (⚙️ icon)
- ✅ Feedback buttons below messages

---

## ❌ Troubleshooting

### Issue: "❌ Failed to activate venv"

**Solution:**
```bash
# Recreate virtual environment
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Try start.sh again
./start.sh
```

### Issue: "⚠️ .env file not found!"

**Solution:**
```bash
# Create .env file
cp env.template .env

# Edit with your credentials
nano .env

# Try start.sh again
./start.sh
```

### Issue: "❌ Diagnostics failed!"

**Solution:**
Check what failed:
```bash
cd tests
python test_startup_diagnostics.py
```

Common issues:
- Missing environment variable
- Invalid credentials
- Port already in use (change PORT=8001)
- Network connectivity issue

### Issue: "Address already in use"

**Solution:**
```bash
# Use a different port
export PORT=8001
./start.sh

# Or kill the existing process
lsof -ti:8000 | xargs kill -9
./start.sh
```

### Issue: "Connection refused"

**Solution:**
- Verify `DATABRICKS_HOST` includes `https://` and ends with `/`
- Check `DATABRICKS_TOKEN` is valid
- Verify network connectivity

---

## 📊 Startup Checklist

Before running `./start.sh`, verify:

- [ ] Python 3.11+ installed
- [ ] Virtual environment created at `.venv/`
- [ ] Requirements installed: `pip install -r requirements.txt`
- [ ] `.env` file created with credentials
- [ ] All 4 required environment variables set:
  - [ ] `GENIE_SPACE_ID`
  - [ ] `DATABRICKS_HOST`
  - [ ] `DATABRICKS_TOKEN`
  - [ ] `VECTOR_SEARCH_NAME`
- [ ] Port 8000 is available (or use custom PORT)
- [ ] Network connection to Databricks is stable

---

## 💡 Tips

### 1. First Time Setup (Complete)
```bash
# 1. Clone/download repository
cd cvs_POC_original_code

# 2. Create virtual environment
python -m venv .venv
source .venv/bin/activate

# 3. Install requirements
pip install -r requirements.txt

# 4. Create .env file
cp env.template .env
nano .env  # Add your credentials

# 5. Run the script
./start.sh
```

### 2. Enable Debug Mode
```bash
# Option A: Edit .env
echo "DEBUG_MODE=true" >> .env
./start.sh

# Option B: Override at runtime
export DEBUG_MODE=true
./start.sh
```

### 3. Use Custom Port
```bash
export PORT=8001
./start.sh
```

### 4. Keep Terminal Open
The terminal will show:
- Request logs
- Error messages
- Debug output (if DEBUG_MODE=true)

Keep it open to see live logs!

### 5. Stop the Application
```
Press Ctrl+C in the terminal
```

---

## 🔄 Repeated Starts (After First Time)

After initial setup, starting the app is simple:

```bash
# One command to start
./start.sh

# Open http://localhost:8000 in browser
# Done!
```

---

## 📚 Next Steps

Once the application is running:

1. **Chat with the Assistant**
   - Type a question in the input field
   - Click Send or press Enter
   - View AI-generated responses

2. **Use Autocomplete**
   - Type 2+ characters
   - See suggestions appear
   - Click to select

3. **Provide Feedback**
   - Rate responses with thumbs up/down
   - Request review if needed
   - Leave optional comments

4. **Create Visualizations**
   - Receive data from queries
   - Click "📊 Create Graph"
   - Select chart type and columns
   - View and export results

5. **Access Settings**
   - Click ⚙️ icon
   - Select client
   - Choose scenario
   - Filter data

---

## 📖 Documentation

For more information, see:

- **[README.md](README.md)** - Complete documentation
- **[STARTUP_GUIDE.md](STARTUP_GUIDE.md)** - Detailed setup instructions
- **[TROUBLESHOOTING_GUIDE.md](TROUBLESHOOTING_GUIDE.md)** - Problem solving
- **[tests/README.md](tests/README.md)** - Testing guide

---

## ✅ Success!

You should see:

```
🚀 Your Organization GenAI Rebate Assistant
====================================

📦 Activating virtual environment...
✓ Virtual environment activated

📄 Loading .env file...
✓ .env loaded

🔐 Checking environment variables...
   ✓ DEBUG_MODE: false
   ✓ PORT: 8000

🔍 Running diagnostics...
✅ ALL CHECKS PASSED - APP IS READY!

🌐 Starting application...
   Open browser: http://localhost:8000
   Press Ctrl+C to stop
```

Then open your browser to `http://localhost:8000` and start using the Your Organization GenAI Rebate Assistant! 🎉

---

## 📞 Need Help?

- Check [TROUBLESHOOTING_GUIDE.md](TROUBLESHOOTING_GUIDE.md) for common issues
- Review [STARTUP_GUIDE.md](STARTUP_GUIDE.md) for detailed configuration
- Run diagnostics: `cd tests && python test_startup_diagnostics.py`
- Check logs in terminal output

**Happy analyzing! 📊**

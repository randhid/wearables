# 3D Glasses Fitting Application

An application that automatically fits glasses frames onto 3D head scans using the FreeCAD API.

## Features

- Web-based interface with 3D visualization
- Support for multiple 3D formats: STL, OBJ, STEP, IGES
- Automatic facial landmark detection
- Intelligent glasses frame positioning
- Export fitted models

## Installation

### Quick Setup (Recommended)

```bash
./setup.sh
```

This automated script will:
- Install `uv` package manager (if not present)
- Create a virtual environment
- Install all Python dependencies
- Install FreeCAD (on Linux)
- Generate sample glasses frames

### Manual Installation

#### 1. Install uv

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```

#### 2. Create Virtual Environment and Install Dependencies

```bash
uv venv
uv pip install -r requirements.txt
```

#### 3. Install FreeCAD

```bash
# Ubuntu/Debian
sudo apt-get install freecad

# Or download from https://www.freecad.org/downloads.php
```

#### 4. Generate Sample Frames

```bash
.venv/bin/python generate_sample_frames.py
```

## Usage

### Start the Web Server

```bash
source .venv/bin/activate
python app.py
```

Or run directly:

```bash
.venv/bin/python app.py
```

Then open your browser to `http://localhost:5000`

### API Endpoints

- `POST /api/upload` - Upload a 3D head scan
- `POST /api/fit-glasses` - Fit glasses to uploaded scan
- `GET /api/download/<file>` - Download fitted model

## Project Structure

- `app.py` - Flask web server
- `freecad_integration/` - FreeCAD API modules
- `facial_detection/` - 3D facial landmark detection
- `models/` - Sample glasses frame models
- `static/` - Web frontend assets
- `uploads/` - Temporary upload directory
- `outputs/` - Generated fitted models

## How It Works

1. Upload a 3D scan of a head
2. The system detects facial landmarks (eyes, nose bridge, ears)
3. Glasses frames are automatically positioned using these landmarks
4. The fitted model can be previewed and downloaded

## License

MIT

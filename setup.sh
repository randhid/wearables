#!/bin/bash

echo "==================================="
echo "3D Glasses Fitting App Setup"
echo "==================================="
echo ""

# Check if uv is installed
echo "Checking for uv package manager..."
if command -v uv &> /dev/null; then
    echo "✓ uv found"
else
    echo "Installing uv..."
    curl -LsSf https://astral.sh/uv/install.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi

echo ""
echo "Creating virtual environment with uv..."
uv venv

echo ""
echo "Installing Python dependencies with uv..."
uv pip install -r requirements.txt

echo ""
# Check if FreeCAD is installed
echo "Checking for FreeCAD installation..."
if command -v freecad &> /dev/null || command -v FreeCAD &> /dev/null; then
    echo "✓ FreeCAD found"
else
    echo "⚠ FreeCAD not found. Installing..."
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        sudo apt-get update
        sudo apt-get install -y freecad
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "Please install FreeCAD from: https://www.freecad.org/downloads.php"
        echo "Or use: brew install --cask freecad"
    else
        echo "Please install FreeCAD from: https://www.freecad.org/downloads.php"
    fi
fi

echo ""
echo "Generating sample glasses frames..."
.venv/bin/python generate_sample_frames.py

echo ""
echo "==================================="
echo "Setup complete!"
echo "==================================="
echo ""
echo "To start the application:"
echo "  source .venv/bin/activate"
echo "  python app.py"
echo ""
echo "Or run directly with:"
echo "  .venv/bin/python app.py"
echo ""
echo "Then open your browser to:"
echo "  http://localhost:5000"
echo ""

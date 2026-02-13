# Technical Documentation - 3D Glasses Fitting Application

## Architecture Overview

This application uses a web-based architecture with the following components:

### Backend (Flask)
- **app.py**: Main web server handling HTTP requests
- **API endpoints**: Upload, fitting, download, model listing

### 3D Processing Modules

#### 1. FreeCAD Integration (`freecad_integration/`)
- **mesh_loader.py**: Loads 3D files in multiple formats (STL, OBJ, STEP, IGES)
  - Primary method: FreeCAD API
  - Fallback: Trimesh library
  
- **glasses_fitter.py**: Performs the actual fitting operation
  - Calculates transformation matrices based on facial landmarks
  - Applies rotation, translation, and scaling to glasses models
  - Exports fitted models

#### 2. Facial Detection (`facial_detection/`)
- **landmark_detector.py**: Detects facial features from 3D scans
  - Uses geometric analysis (PCA, clustering)
  - Detects: eyes, nose bridge, ears
  - Works with any head orientation

### Frontend (`templates/`, `static/`)
- **index.html**: Web interface
- **app.js**: Client-side logic, file upload, status updates
- Uses Three.js for potential 3D visualization

## How the Fitting Algorithm Works

### Step 1: Landmark Detection
1. **Mesh Orientation**: Use PCA to find principal axes of the head
2. **Face Region Extraction**: Identify forward-facing region
3. **Eye Detection**: Find symmetric features at appropriate height
4. **Nose Bridge**: Calculated as midpoint between eyes
5. **Ear Detection**: Find lateral-most points at eye level

### Step 2: Transformation Calculation
1. **Translation**: Position glasses at nose bridge
2. **Rotation**: Align with eye axis and face normal
3. **Scaling**: Adjust based on inter-pupillary distance (IPD)

### Step 3: Model Fitting
1. Load head scan and glasses frame
2. Apply calculated transformation to glasses
3. Export fitted model

## Coordinate System

The algorithm assumes the following coordinate conventions:
- **X-axis**: Left-right (positive = right)
- **Y-axis**: Forward-back (positive = forward)
- **Z-axis**: Up-down (positive = up)

Note: The landmark detector automatically handles different coordinate systems through PCA.

## File Format Support

### Input (Head Scans)
- **STL**: Binary or ASCII, direct mesh import
- **OBJ**: With or without textures
- **STEP**: CAD format, tessellated to mesh
- **IGES**: CAD format, tessellated to mesh

### Output
- **STL**: Binary format for maximum compatibility

## API Reference

### POST `/api/upload`
Upload a 3D head scan.

**Request**: `multipart/form-data` with file
**Response**:
```json
{
  "success": true,
  "filename": "scan.stl",
  "stats": {
    "vertices": 15000,
    "faces": 30000
  }
}
```

### POST `/api/fit-glasses`
Fit glasses to uploaded scan.

**Request**:
```json
{
  "scan_filename": "scan.stl",
  "glasses_model": "default_frame"
}
```

**Response**:
```json
{
  "success": true,
  "output_file": "fitted_glasses_20260213_120000.stl",
  "landmarks": {
    "left_eye": [x, y, z],
    "right_eye": [x, y, z],
    "nose_bridge": [x, y, z],
    "left_ear": [x, y, z],
    "right_ear": [x, y, z]
  }
}
```

### GET `/api/download/<filename>`
Download fitted model.

### GET `/api/models`
List available glasses frames.

**Response**:
```json
{
  "models": ["default_frame", "round_frame"]
}
```

## Customization

### Adding New Glasses Frames
1. Create STL file with glasses model
2. Place in `models/` directory
3. Frame will automatically appear in UI

### Glasses Frame Design Guidelines
- Center the model at origin (0, 0, 0)
- Orient with lenses facing +Y direction
- Typical dimensions:
  - Inter-lens distance: 63mm
  - Lens width: 45-55mm
  - Temple length: 135-145mm

### Improving Landmark Detection
The landmark detector can be enhanced by:
- Adding machine learning models (MediaPipe, etc.)
- Using texture/color information if available
- Implementing iterative refinement
- Adding user-adjustable parameters

## Dependencies

### Required
- Flask: Web framework
- NumPy: Numerical operations
- Trimesh: 3D mesh processing (fallback)
- SciPy: Scientific computing (PCA, spatial operations)
- OpenCV: Computer vision utilities

### Optional
- FreeCAD: CAD operations (recommended for STEP/IGES)
- Open3D: Advanced 3D processing

## Performance Considerations

### File Size Limits
- Maximum upload: 100MB (configurable in app.py)
- Recommended scan resolution: 50,000-200,000 vertices

### Processing Time
- Upload: <1 second
- Landmark detection: 1-5 seconds
- Fitting: <1 second
- Total: 2-7 seconds for typical scans

### Memory Usage
- Proportional to mesh complexity
- Typical usage: 100-500MB for standard scans

## Troubleshooting

### FreeCAD Not Found
- Install via package manager: `sudo apt-get install freecad`
- Or download from: https://www.freecad.org/downloads.php
- Application will fall back to Trimesh if FreeCAD unavailable

### Landmark Detection Issues
- Ensure head scan is complete (includes eyes, nose, ears)
- Check scan orientation (try rotating 90°)
- Verify sufficient mesh resolution

### Poor Fitting Results
- Check detected landmarks in UI
- Verify glasses frame model is properly centered
- Adjust scaling in `glasses_fitter.py` if needed

## Future Enhancements

### Potential Improvements
1. **Real-time 3D preview** in web interface
2. **Manual landmark adjustment** UI
3. **Multiple glasses frame styles** library
4. **Export to various formats** (OBJ, GLTF)
5. **Batch processing** of multiple scans
6. **ML-based landmark detection** for higher accuracy
7. **Custom frame designer** interface
8. **Face shape analysis** for frame recommendations

## License
MIT License - See LICENSE file for details

## Credits
- Uses FreeCAD API for CAD operations
- Trimesh for mesh processing
- Flask for web framework
- Three.js for 3D visualization

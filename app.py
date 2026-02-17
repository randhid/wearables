"""
Flask web server for 3D glasses fitting application
"""
import os
from flask import Flask, request, jsonify, send_file, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
import traceback

from freecad_integration.mesh_loader import load_mesh
from freecad_integration.glasses_fitter import GlassesFitter
from facial_detection.landmark_detector import FacialLandmarkDetector

app = Flask(__name__)
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
MODELS_FOLDER = 'models'
ALLOWED_EXTENSIONS = {'stl', 'obj', 'step', 'stp', 'iges', 'igs'}

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['OUTPUT_FOLDER'] = OUTPUT_FOLDER
app.config['MAX_CONTENT_LENGTH'] = 100 * 1024 * 1024  # 100MB max file size

# Ensure directories exist
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)
os.makedirs(MODELS_FOLDER, exist_ok=True)

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Serve the main web interface"""
    return render_template('index.html')

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle 3D head scan upload"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': f'Invalid file type. Allowed: {ALLOWED_EXTENSIONS}'}), 400
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        # Validate the file can be loaded
        try:
            mesh = load_mesh(filepath)
            stats = {
                'vertices': len(mesh['vertices']) if 'vertices' in mesh else 0,
                'faces': len(mesh['faces']) if 'faces' in mesh else 0
            }
        except Exception as e:
            return jsonify({'error': f'Failed to load 3D file: {str(e)}'}), 400
        
        return jsonify({
            'success': True,
            'filename': filename,
            'stats': stats
        })
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/fit-glasses', methods=['POST'])
def fit_glasses():
    """Fit glasses frames to the uploaded head scan"""
    try:
        data = request.json
        scan_filename = data.get('scan_filename')
        glasses_model = data.get('glasses_model', 'default_frame')
        
        if not scan_filename:
            return jsonify({'error': 'No scan filename provided'}), 400
        
        scan_path = os.path.join(app.config['UPLOAD_FOLDER'], secure_filename(scan_filename))
        if not os.path.exists(scan_path):
            return jsonify({'error': 'Scan file not found'}), 404
        
        glasses_path = os.path.join(MODELS_FOLDER, f'{glasses_model}.stl')
        if not os.path.exists(glasses_path):
            return jsonify({'error': f'Glasses model not found: {glasses_model}'}), 404
        
        # Load the head scan
        head_mesh = load_mesh(scan_path)
        
        # Detect facial landmarks
        detector = FacialLandmarkDetector()
        landmarks = detector.detect(head_mesh)
        
        # Fit glasses using FreeCAD
        fitter = GlassesFitter()
        fitted_model_path = fitter.fit_glasses(
            head_scan_path=scan_path,
            glasses_path=glasses_path,
            landmarks=landmarks,
            output_dir=app.config['OUTPUT_FOLDER']
        )
        
        output_filename = os.path.basename(fitted_model_path)
        
        return jsonify({
            'success': True,
            'output_file': output_filename,
            'landmarks': {
                'left_eye': landmarks.get('left_eye', [0, 0, 0]),
                'right_eye': landmarks.get('right_eye', [0, 0, 0]),
                'nose_bridge': landmarks.get('nose_bridge', [0, 0, 0]),
                'left_ear': landmarks.get('left_ear', [0, 0, 0]),
                'right_ear': landmarks.get('right_ear', [0, 0, 0])
            }
        })
    
    except Exception as e:
        traceback.print_exc()
        return jsonify({'error': str(e)}), 500

@app.route('/api/download/<filename>')
def download_file(filename):
    """Download the fitted model or serve for viewing"""
    try:
        filename = secure_filename(filename)
        
        # Check in outputs folder first
        filepath = os.path.join(app.config['OUTPUT_FOLDER'], filename)
        if os.path.exists(filepath):
            # Check if it's a download request (has download parameter)
            if request.args.get('download') == '1':
                return send_file(filepath, as_attachment=True)
            else:
                return send_file(filepath, as_attachment=False, mimetype='application/octet-stream')
        
        # Check in uploads folder
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        if os.path.exists(filepath):
            if request.args.get('download') == '1':
                return send_file(filepath, as_attachment=True)
            else:
                return send_file(filepath, as_attachment=False, mimetype='application/octet-stream')
        
        return jsonify({'error': 'File not found'}), 404
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/models')
def list_models():
    """List available glasses frame models"""
    try:
        models = []
        if os.path.exists(MODELS_FOLDER):
            for filename in os.listdir(MODELS_FOLDER):
                if filename.endswith('.stl'):
                    models.append(filename.replace('.stl', ''))
        
        return jsonify({'models': models})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("Starting 3D Glasses Fitting Application...")
    print(f"Upload folder: {os.path.abspath(UPLOAD_FOLDER)}")
    print(f"Output folder: {os.path.abspath(OUTPUT_FOLDER)}")
    print(f"Models folder: {os.path.abspath(MODELS_FOLDER)}")
    app.run(debug=True, host='0.0.0.0', port=5000)

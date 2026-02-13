// 3D Glasses Fitting Application - Frontend JavaScript

let scene, camera, renderer, controls;
let uploadedFileName = null;
let outputFileName = null;

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    setupEventListeners();
    loadAvailableModels();
    initThreeJS();
});

function setupEventListeners() {
    document.getElementById('fileInput').addEventListener('change', handleFileUpload);
    document.getElementById('fitButton').addEventListener('click', handleFitGlasses);
    document.getElementById('downloadButton').addEventListener('click', handleDownload);
}

function loadAvailableModels() {
    fetch('/api/models')
        .then(response => response.json())
        .then(data => {
            const select = document.getElementById('glassesSelect');
            select.innerHTML = '';
            
            if (data.models && data.models.length > 0) {
                data.models.forEach(model => {
                    const option = document.createElement('option');
                    option.value = model;
                    option.textContent = model.replace('_', ' ').replace(/-/g, ' ').toUpperCase();
                    select.appendChild(option);
                });
            } else {
                const option = document.createElement('option');
                option.value = 'default_frame';
                option.textContent = 'Default Frame (will be created)';
                select.appendChild(option);
            }
        })
        .catch(error => {
            console.error('Error loading models:', error);
        });
}

function handleFileUpload(event) {
    const file = event.target.files[0];
    if (!file) return;
    
    const formData = new FormData();
    formData.append('file', file);
    
    showStatus('fileStatus', 'Uploading...', 'info');
    
    fetch('/api/upload', {
        method: 'POST',
        body: formData
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            uploadedFileName = data.filename;
            showStatus('fileStatus', 
                `✓ Uploaded: ${data.filename}<br>Vertices: ${data.stats.vertices.toLocaleString()}, Faces: ${data.stats.faces.toLocaleString()}`, 
                'success');
            document.getElementById('fitButton').disabled = false;
            
            // Update viewer
            document.getElementById('viewer').innerHTML = '3D scan loaded successfully<br>Click "Fit Glasses" to continue';
        } else {
            showStatus('fileStatus', `Error: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        showStatus('fileStatus', `Upload failed: ${error.message}`, 'error');
    });
}

function handleFitGlasses() {
    if (!uploadedFileName) {
        showStatus('fittingStatus', 'Please upload a head scan first', 'error');
        return;
    }
    
    const glassesModel = document.getElementById('glassesSelect').value;
    const fitButton = document.getElementById('fitButton');
    
    fitButton.disabled = true;
    fitButton.innerHTML = '<span class="loader"></span> Fitting...';
    showStatus('fittingStatus', 'Detecting facial landmarks and fitting glasses...', 'info');
    
    fetch('/api/fit-glasses', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            scan_filename: uploadedFileName,
            glasses_model: glassesModel
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            outputFileName = data.output_file;
            showStatus('fittingStatus', '✓ Glasses fitted successfully!', 'success');
            document.getElementById('downloadButton').disabled = false;
            
            // Display landmarks
            displayLandmarks(data.landmarks);
            
            // Update viewer
            document.getElementById('viewer').innerHTML = 'Glasses fitted successfully!<br>Download the model below';
        } else {
            showStatus('fittingStatus', `Error: ${data.error}`, 'error');
        }
    })
    .catch(error => {
        showStatus('fittingStatus', `Fitting failed: ${error.message}`, 'error');
    })
    .finally(() => {
        fitButton.disabled = false;
        fitButton.innerHTML = 'Fit Glasses to Head';
    });
}

function handleDownload() {
    if (!outputFileName) {
        showStatus('fittingStatus', 'No fitted model available', 'error');
        return;
    }
    
    window.location.href = `/api/download/${outputFileName}`;
}

function displayLandmarks(landmarks) {
    const landmarksInfo = document.getElementById('landmarksInfo');
    const landmarksList = document.getElementById('landmarksList');
    
    landmarksInfo.style.display = 'block';
    
    landmarksList.innerHTML = `
        <div class="landmark-item"><strong>Left Eye:</strong> ${formatCoords(landmarks.left_eye)}</div>
        <div class="landmark-item"><strong>Right Eye:</strong> ${formatCoords(landmarks.right_eye)}</div>
        <div class="landmark-item"><strong>Nose Bridge:</strong> ${formatCoords(landmarks.nose_bridge)}</div>
        <div class="landmark-item"><strong>Left Ear:</strong> ${formatCoords(landmarks.left_ear)}</div>
        <div class="landmark-item"><strong>Right Ear:</strong> ${formatCoords(landmarks.right_ear)}</div>
    `;
}

function formatCoords(coords) {
    return `(${coords[0].toFixed(2)}, ${coords[1].toFixed(2)}, ${coords[2].toFixed(2)})`;
}

function showStatus(elementId, message, type) {
    const element = document.getElementById(elementId);
    element.innerHTML = message;
    element.className = `status ${type}`;
    element.style.display = 'block';
}

function initThreeJS() {
    // This is a placeholder for a full Three.js viewer
    // In a production app, you would load and render the 3D models here
    console.log('Three.js initialized');
}

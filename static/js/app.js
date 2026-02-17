// 3D Glasses Fitting Application - Frontend JavaScript

let scene, camera, renderer, controls;
let uploadedFileName = null;
let outputFileName = null;
let headMesh = null;
let glassesMesh = null;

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
            
            // Load and display the 3D model
            loadSTLModel(data.filename, false);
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
            
            // Load and display the fitted glasses
            loadSTLModel(data.output_file, true);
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
    
    // Add download parameter to force download
    window.location.href = `/api/download/${outputFileName}?download=1`;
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
    const container = document.getElementById('viewer');
    
    // Create scene
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf0f0f0);
    
    // Create camera
    camera = new THREE.PerspectiveCamera(
        45,
        container.clientWidth / container.clientHeight,
        0.01,
        1000
    );
    // Position camera to view model with Z-up orientation
    // Our models: X=left/right, Y=forward/back, Z=up/down
    // Three.js default: X=left/right, Y=up/down, Z=forward/back
    // So we position camera looking down -Y axis with Z pointing up
    camera.position.set(0.3, -0.5, 0.3);
    camera.up.set(0, 0, 1); // Set Z as up direction
    camera.lookAt(0, 0, 0);
    
    // Create renderer
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(container.clientWidth, container.clientHeight);
    renderer.setPixelRatio(window.devicePixelRatio);
    container.innerHTML = '';
    container.appendChild(renderer.domElement);
    
    // Add lights
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);
    
    const directionalLight1 = new THREE.DirectionalLight(0xffffff, 0.8);
    directionalLight1.position.set(1, -1, 1);
    scene.add(directionalLight1);
    
    const directionalLight2 = new THREE.DirectionalLight(0xffffff, 0.4);
    directionalLight2.position.set(-1, 1, -0.5);
    scene.add(directionalLight2);
    
    // Add orbit controls
    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.05;
    controls.screenSpacePanning = false;
    controls.minDistance = 0.1;
    controls.maxDistance = 2;
    
    // Add grid helper on XY plane (horizontal) since Z is up
    const gridHelper = new THREE.GridHelper(0.5, 10, 0x888888, 0xcccccc);
    gridHelper.rotation.x = Math.PI / 2; // Rotate to XY plane
    scene.add(gridHelper);
    
    // Add axes helper (Red=X, Green=Y, Blue=Z)
    const axesHelper = new THREE.AxesHelper(0.2);
    scene.add(axesHelper);
    
    // Handle window resize
    window.addEventListener('resize', onWindowResize);
    
    // Start animation loop
    animate();
    
    console.log('Three.js initialized with Z-up orientation');
}

function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
}

function onWindowResize() {
    const container = document.getElementById('viewer');
    camera.aspect = container.clientWidth / container.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(container.clientWidth, container.clientHeight);
}

function loadSTLModel(filename, isGlasses = false) {
    const loader = new THREE.STLLoader();
    const url = `/api/download/${filename}`;
    
    console.log(`Loading ${isGlasses ? 'glasses' : 'head'} model: ${filename}`);
    
    loader.load(
        url,
        function(geometry) {
            console.log(`Loaded geometry - vertices: ${geometry.attributes.position.count}`);
            
            // Remove previous mesh if exists
            if (isGlasses && glassesMesh) {
                scene.remove(glassesMesh);
                console.log('Removed previous glasses mesh');
            } else if (!isGlasses && headMesh) {
                scene.remove(headMesh);
                console.log('Removed previous head mesh');
            }
            
            // Compute normals first
            geometry.computeVertexNormals();
            
            // Create material
            const material = new THREE.MeshPhongMaterial({
                color: isGlasses ? 0x2196F3 : 0xFFDBB5,
                specular: 0x111111,
                shininess: 200,
                flatShading: false,
                side: THREE.DoubleSide
            });
            
            // Create mesh
            const mesh = new THREE.Mesh(geometry, material);
            
            // DON'T center the geometry - we want to preserve positioning
            // Just compute bounding box for camera
            geometry.computeBoundingBox();
            
            // Add to scene
            scene.add(mesh);
            console.log(`Added ${isGlasses ? 'glasses' : 'head'} to scene`);
            
            // Store reference
            if (isGlasses) {
                glassesMesh = mesh;
                glassesMesh.material.transparent = true;
                glassesMesh.material.opacity = 0.8;
                console.log('Glasses mesh created with blue color and transparency');
            } else {
                headMesh = mesh;
                console.log('Head mesh created with skin tone');
            }
            
            // Adjust camera to fit model
            fitCameraToModel();
        },
        function(progress) {
            if (progress.total > 0) {
                console.log('Loading: ' + (progress.loaded / progress.total * 100).toFixed(1) + '%');
            }
        },
        function(error) {
            console.error('Error loading STL:', error);
            showStatus(isGlasses ? 'fittingStatus' : 'fileStatus', 
                `Failed to load ${isGlasses ? 'glasses' : 'head'} model`, 'error');
        }
    );
}

function fitCameraToModel() {
    if (!headMesh && !glassesMesh) return;
    
    console.log('Fitting camera to models...');
    console.log('Head mesh:', headMesh ? 'present' : 'missing');
    console.log('Glasses mesh:', glassesMesh ? 'present' : 'missing');
    
    // Calculate bounding box of all objects
    const box = new THREE.Box3();
    if (headMesh) {
        box.expandByObject(headMesh);
        console.log('Head bounds:', headMesh.geometry.boundingBox);
    }
    if (glassesMesh) {
        box.expandByObject(glassesMesh);
        console.log('Glasses bounds:', glassesMesh.geometry.boundingBox);
    }
    
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    
    console.log('Combined box size:', size);
    console.log('Combined box center:', center);
    
    const maxDim = Math.max(size.x, size.y, size.z);
    const fov = camera.fov * (Math.PI / 180);
    let cameraZ = Math.abs(maxDim / 2 / Math.tan(fov / 2));
    
    cameraZ *= 1.8; // Add some padding
    
    // Position camera looking at face from front-side
    // Model: X=left/right, Y=front/back, Z=up/down
    // Camera position: slightly to right, back from face, and up
    camera.position.set(center.x + cameraZ * 0.3, center.y - cameraZ * 0.8, center.z + cameraZ * 0.5);
    camera.lookAt(center);
    
    controls.target.copy(center);
    controls.update();
    
    console.log('Camera positioned at:', camera.position);
    console.log('Looking at:', center);
}

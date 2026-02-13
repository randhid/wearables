"""
3D Facial landmark detection for head scans
Uses geometric analysis to detect key facial features
"""
import numpy as np
from scipy.spatial import KDTree
from scipy.ndimage import gaussian_filter

class FacialLandmarkDetector:
    """Detect facial landmarks on 3D head scans"""
    
    def __init__(self):
        pass
    
    def detect(self, mesh_data):
        """
        Detect facial landmarks from 3D mesh
        
        Args:
            mesh_data: Dict with 'vertices' and 'faces' keys
            
        Returns:
            Dict with landmark positions:
                - left_eye: [x, y, z]
                - right_eye: [x, y, z]
                - nose_bridge: [x, y, z]
                - left_ear: [x, y, z]
                - right_ear: [x, y, z]
        """
        vertices = mesh_data['vertices']
        
        # Step 1: Orient the mesh and find the front face
        oriented_params = self._orient_mesh(vertices)
        
        # Step 2: Detect facial plane (front of head)
        face_region = self._detect_face_region(vertices, oriented_params)
        
        # Step 3: Find eye positions
        left_eye, right_eye = self._detect_eyes(face_region, oriented_params)
        
        # Step 4: Find nose bridge (between eyes)
        nose_bridge = self._detect_nose_bridge(left_eye, right_eye, face_region)
        
        # Step 5: Find ear positions
        left_ear, right_ear = self._detect_ears(vertices, oriented_params, left_eye, right_eye)
        
        return {
            'left_eye': left_eye.tolist(),
            'right_eye': right_eye.tolist(),
            'nose_bridge': nose_bridge.tolist(),
            'left_ear': left_ear.tolist(),
            'right_ear': right_ear.tolist()
        }
    
    def _orient_mesh(self, vertices):
        """Determine mesh orientation and principal axes"""
        # Center the mesh
        center = np.mean(vertices, axis=0)
        centered = vertices - center
        
        # PCA to find principal axes
        cov = np.cov(centered.T)
        eigenvalues, eigenvectors = np.linalg.eig(cov)
        
        # Sort by eigenvalues
        idx = eigenvalues.argsort()[::-1]
        eigenvalues = eigenvalues[idx]
        eigenvectors = eigenvectors[:, idx]
        
        # Determine up direction (typically longest axis for a head)
        up_axis = eigenvectors[:, 0]
        
        # Determine front direction (where most vertices are visible)
        # Project onto the plane perpendicular to up_axis
        forward_axis = eigenvectors[:, 1]
        right_axis = eigenvectors[:, 2]
        
        # Calculate bounds
        min_bounds = np.min(vertices, axis=0)
        max_bounds = np.max(vertices, axis=0)
        
        return {
            'center': center,
            'up_axis': up_axis,
            'forward_axis': forward_axis,
            'right_axis': right_axis,
            'min_bounds': min_bounds,
            'max_bounds': max_bounds,
            'vertices_centered': centered
        }
    
    def _detect_face_region(self, vertices, params):
        """Detect the front face region of the head"""
        # Get vertices in the front half
        forward_proj = np.dot(vertices - params['center'], params['forward_axis'])
        
        # Face is typically in the forward-most region
        threshold = np.percentile(forward_proj, 75)
        face_mask = forward_proj > threshold
        
        # Also constrain to upper-middle region (where eyes are)
        up_proj = np.dot(vertices - params['center'], params['up_axis'])
        up_center = np.median(up_proj)
        up_range = np.ptp(up_proj)
        
        # Eyes are typically in upper 30-70% of head
        face_mask &= (up_proj > up_center - 0.2 * up_range) & (up_proj < up_center + 0.3 * up_range)
        
        return vertices[face_mask]
    
    def _detect_eyes(self, face_region, params):
        """Detect eye positions using symmetry and geometric features"""
        if len(face_region) == 0:
            # Fallback: estimate based on head center and typical proportions
            center = params['center']
            right = params['right_axis']
            up = params['up_axis']
            forward = params['forward_axis']
            
            # Typical eye positions relative to head center
            eye_height = 0.1  # Slightly above center
            eye_separation = 0.063  # Typical 63mm between eyes
            eye_depth = 0.05  # Forward from center
            
            left_eye = center + eye_separation/2 * right + eye_height * up + eye_depth * forward
            right_eye = center - eye_separation/2 * right + eye_height * up + eye_depth * forward
            
            return left_eye, right_eye
        
        # Project face region onto right axis (left-right)
        right_proj = np.dot(face_region - params['center'], params['right_axis'])
        
        # Find two symmetric peaks (left and right eyes)
        # Eyes should be at similar heights and symmetric about center
        
        # Split into left and right halves
        left_mask = right_proj > 0
        right_mask = right_proj < 0
        
        left_region = face_region[left_mask]
        right_region = face_region[right_mask]
        
        if len(left_region) > 0 and len(right_region) > 0:
            # Find the most forward points in each half (eye sockets often protrude)
            forward_proj_left = np.dot(left_region - params['center'], params['forward_axis'])
            forward_proj_right = np.dot(right_region - params['center'], params['forward_axis'])
            
            # Get top percentile forward points
            left_eye_candidates = left_region[forward_proj_left > np.percentile(forward_proj_left, 85)]
            right_eye_candidates = right_region[forward_proj_right > np.percentile(forward_proj_right, 85)]
            
            # Take mean position
            left_eye = np.mean(left_eye_candidates, axis=0) if len(left_eye_candidates) > 0 else np.mean(left_region, axis=0)
            right_eye = np.mean(right_eye_candidates, axis=0) if len(right_eye_candidates) > 0 else np.mean(right_region, axis=0)
        else:
            # Fallback
            left_eye = params['center'] + 0.03 * params['right_axis']
            right_eye = params['center'] - 0.03 * params['right_axis']
        
        return left_eye, right_eye
    
    def _detect_nose_bridge(self, left_eye, right_eye, face_region):
        """Detect nose bridge position (between eyes)"""
        # Nose bridge is approximately midpoint between eyes
        midpoint = (left_eye + right_eye) / 2
        
        if len(face_region) > 0:
            # Find points near the midpoint
            distances = np.linalg.norm(face_region - midpoint, axis=1)
            nearest_idx = np.argmin(distances)
            nose_bridge = face_region[nearest_idx]
        else:
            nose_bridge = midpoint
        
        return nose_bridge
    
    def _detect_ears(self, vertices, params, left_eye, right_eye):
        """Detect ear positions based on head geometry"""
        eye_center = (left_eye + right_eye) / 2
        eye_vector = right_eye - left_eye
        eye_distance = np.linalg.norm(eye_vector)
        
        # Ears are typically:
        # - At similar height to eyes (or slightly lower)
        # - About 1.5-2x eye distance from center
        # - Behind the face plane
        
        # Project vertices onto right axis
        right_proj = np.dot(vertices - params['center'], params['right_axis'])
        
        # Find leftmost and rightmost points at approximately eye height
        up_proj = np.dot(vertices - eye_center, params['up_axis'])
        height_tolerance = eye_distance * 0.3
        
        ear_height_mask = np.abs(up_proj) < height_tolerance
        
        # Left ear: furthest left point at ear height
        left_candidates = vertices[ear_height_mask & (right_proj > 0)]
        if len(left_candidates) > 0:
            left_ear_idx = np.argmax(np.dot(left_candidates - params['center'], params['right_axis']))
            left_ear = left_candidates[left_ear_idx]
        else:
            # Estimate
            left_ear = eye_center + 1.5 * eye_distance * params['right_axis']
        
        # Right ear: furthest right point at ear height
        right_candidates = vertices[ear_height_mask & (right_proj < 0)]
        if len(right_candidates) > 0:
            right_ear_idx = np.argmin(np.dot(right_candidates - params['center'], params['right_axis']))
            right_ear = right_candidates[right_ear_idx]
        else:
            # Estimate
            right_ear = eye_center - 1.5 * eye_distance * params['right_axis']
        
        return left_ear, right_ear

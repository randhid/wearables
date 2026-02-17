"""
Glasses fitting module using FreeCAD for 3D transformations
"""
import os
import sys
import numpy as np
from datetime import datetime

class GlassesFitter:
    """Fit glasses frames onto a 3D head scan"""
    
    def __init__(self):
        self.setup_freecad()
    
    def setup_freecad(self):
        """Set up FreeCAD imports"""
        try:
            import FreeCAD
            import Part
            import Mesh
            self.FreeCAD = FreeCAD
            self.Part = Part
            self.Mesh = Mesh
            self.freecad_available = True
        except ImportError:
            # Try common installation paths
            freecad_paths = [
                '/usr/lib/freecad/lib',
                '/usr/lib/freecad-python3/lib',
                '/usr/local/lib/freecad/lib',
                '/Applications/FreeCAD.app/Contents/Resources/lib'
            ]
            
            for path in freecad_paths:
                if os.path.exists(path) and path not in sys.path:
                    sys.path.append(path)
            
            try:
                import FreeCAD
                import Part
                import Mesh
                self.FreeCAD = FreeCAD
                self.Part = Part
                self.Mesh = Mesh
                self.freecad_available = True
            except ImportError:
                print("Warning: FreeCAD not available, using basic positioning")
                self.freecad_available = False
    
    def fit_glasses(self, head_scan_path, glasses_path, landmarks, output_dir):
        """
        Fit glasses to head scan using detected landmarks
        
        Args:
            head_scan_path: Path to head scan file
            glasses_path: Path to glasses frame model
            landmarks: Dictionary of detected facial landmarks
            output_dir: Output directory for fitted model
            
        Returns:
            Path to output file
        """
        if self.freecad_available:
            return self._fit_with_freecad(head_scan_path, glasses_path, landmarks, output_dir)
        else:
            return self._fit_with_trimesh(head_scan_path, glasses_path, landmarks, output_dir)
    
    def _fit_with_freecad(self, head_scan_path, glasses_path, landmarks, output_dir):
        """Fit glasses using FreeCAD API"""
        # Create new document
        doc = self.FreeCAD.newDocument("GlassesFitting")
        
        # Import head scan
        ext = os.path.splitext(head_scan_path)[1].lower()
        if ext in ['.stl', '.obj']:
            self.Mesh.insert(head_scan_path, doc.Name)
            head_obj = doc.ActiveObject
            head_obj.Label = "Head"
        else:
            self.Part.insert(head_scan_path, doc.Name)
            head_obj = doc.ActiveObject
            head_obj.Label = "Head"
        
        # Import glasses
        self.Mesh.insert(glasses_path, doc.Name)
        glasses_obj = doc.ActiveObject
        glasses_obj.Label = "Glasses"
        
        # Calculate transformation based on landmarks
        transform = self._calculate_transform(landmarks)
        
        # Apply transformation to glasses
        placement = self.FreeCAD.Placement()
        
        # Set translation
        placement.Base = self.FreeCAD.Vector(
            transform['translation'][0],
            transform['translation'][1],
            transform['translation'][2]
        )
        
        # Set rotation (convert from rotation matrix to Euler angles)
        rotation_angles = self._rotation_matrix_to_euler(transform['rotation'])
        placement.Rotation = self.FreeCAD.Rotation(
            rotation_angles[0],
            rotation_angles[1],
            rotation_angles[2]
        )
        
        # Set scale
        scale = transform['scale']
        glasses_obj.Placement = placement
        
        # Apply scaling (FreeCAD doesn't have direct scale in Placement)
        # We need to create a scaled copy
        if abs(scale - 1.0) > 0.01:
            # Create transformation matrix for scaling
            matrix = self.FreeCAD.Matrix()
            matrix.scale(scale, scale, scale)
            glasses_obj.Mesh.transform(matrix)
        
        # Export combined model
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"fitted_glasses_{timestamp}.stl"
        output_path = os.path.join(output_dir, output_filename)
        
        # Export glasses in fitted position
        glasses_obj.Mesh.write(output_path)
        
        # Close document
        self.FreeCAD.closeDocument(doc.Name)
        
        return output_path
    
    def _fit_with_trimesh(self, head_scan_path, glasses_path, landmarks, output_dir):
        """Fallback fitting using trimesh"""
        import trimesh
        
        # Load meshes
        head = trimesh.load(head_scan_path)
        glasses = trimesh.load(glasses_path)
        
        # Calculate transformation
        transform = self._calculate_transform(landmarks)
        
        # Create transformation matrix
        matrix = np.eye(4)
        matrix[:3, :3] = transform['rotation'] * transform['scale']
        matrix[:3, 3] = transform['translation']
        
        # Apply transformation
        glasses.apply_transform(matrix)
        
        # Export
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"fitted_glasses_{timestamp}.stl"
        output_path = os.path.join(output_dir, output_filename)
        
        glasses.export(output_path)
        
        return output_path
    
    def _calculate_transform(self, landmarks):
        """
        Calculate transformation matrix from landmarks
        
        Args:
            landmarks: Dict with keys 'left_eye', 'right_eye', 'nose_bridge', 'left_ear', 'right_ear'
            
        Returns:
            Dict with 'translation', 'rotation', 'scale'
        """
        # Extract landmark positions
        left_eye = np.array(landmarks.get('left_eye', [0, 0, 0]))
        right_eye = np.array(landmarks.get('right_eye', [0, 0, 0]))
        nose_bridge = np.array(landmarks.get('nose_bridge', [0, 0, 0]))
        
        # Calculate center position (nose bridge)
        translation = nose_bridge
        
        # Calculate orientation from eye positions
        eye_vector = right_eye - left_eye
        eye_distance = np.linalg.norm(eye_vector)
        
        # Normalize eye vector (this becomes the X-axis of glasses)
        x_axis = eye_vector / (eye_distance + 1e-6)
        
        # Assume Z-axis is up (adjust based on scan orientation)
        z_axis = np.array([0, 0, 1])
        
        # Calculate Y-axis (forward direction)
        y_axis = np.cross(z_axis, x_axis)
        y_axis = y_axis / (np.linalg.norm(y_axis) + 1e-6)
        
        # Recalculate Z-axis to ensure orthogonality
        z_axis = np.cross(x_axis, y_axis)
        
        # Build rotation matrix
        rotation = np.column_stack([x_axis, y_axis, z_axis])
        
        # Calculate scale based on eye distance
        # Typical adult eye distance is about 63mm = 0.063m
        # Adjust scale so glasses fit the detected eye distance
        typical_eye_distance = 0.063  # meters (our models are in meters)
        scale = eye_distance / typical_eye_distance if eye_distance > 0 else 1.0
        
        return {
            'translation': translation,
            'rotation': rotation,
            'scale': scale
        }
    
    def _rotation_matrix_to_euler(self, R):
        """Convert rotation matrix to Euler angles (XYZ convention)"""
        sy = np.sqrt(R[0, 0] * R[0, 0] + R[1, 0] * R[1, 0])
        
        singular = sy < 1e-6
        
        if not singular:
            x = np.arctan2(R[2, 1], R[2, 2])
            y = np.arctan2(-R[2, 0], sy)
            z = np.arctan2(R[1, 0], R[0, 0])
        else:
            x = np.arctan2(-R[1, 2], R[1, 1])
            y = np.arctan2(-R[2, 0], sy)
            z = 0
        
        return np.degrees([x, y, z])

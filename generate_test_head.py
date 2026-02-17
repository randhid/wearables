"""
Generate a simple 3D head model for testing the glasses fitting application
"""
import numpy as np
import trimesh
from trimesh.primitives import Sphere, Cylinder, Box

def create_test_head(output_path='test_head.stl'):
    """
    Create a simple anatomically-inspired head model with facial features
    """
    meshes = []
    
    # Main head (ellipsoid)
    head = Sphere(radius=100, subdivisions=3)
    # Convert to mesh and stretch to make more head-shaped
    head_mesh = head.to_mesh()
    head_mesh.apply_scale([0.85, 1.0, 1.1])  # narrower width, taller
    meshes.append(head_mesh)
    
    # Neck.to_mesh()
    neck = Cylinder(radius=50, height=40)
    neck.apply_translation([0, 0, -100])
    meshes.append(neck)
    
    # Face features (add protrusions for detection)
    
    # Nose area (forward protrusion) - make it more prominent
    nose_base = Box(extents=[15, 30, 25]).to_mesh()
    nose_base.apply_translation([0, 70, 15])
    meshes.append(nose_base)
    
    # Nose tip
    nose_tip = Sphere(radius=10, subdivisions=2).to_mesh()
    nose_tip.apply_scale([0.8, 1.2, 1.0])
    nose_tip.apply_translation([0, 85, 10])
    meshes.append(nose_tip)
    
    # Eye sockets (indentations simulated by adding eye bulges)
    eye_separation = 63  # Standard inter-pupillary distance in mm
    eye_height = 30  # Height of eyes from center
    eye_depth = 55  # Forward position
    
    # Left eye area
    left_eye = Sphere(radius=15, subdivisions=2).to_mesh()
    left_eye.apply_translation([eye_separation/2, eye_depth, eye_height])
    meshes.append(left_eye)
    
    # Right eye area  
    right_eye = Sphere(radius=15, subdivisions=2).to_mesh()
    right_eye.apply_translation([-eye_separation/2, eye_depth, eye_height])
    meshes.append(right_eye)
    
    # Brow ridge
    brow = Box(extents=[80, 15, 10]).to_mesh()
    brow = Box(extents=[80, 15, 10])
    brow.apply_translation([0, 60, 45])
    meshes.append(brow)
    
    # Ears
    ear_width = 20
    ear_height = 40
    ear_depth = 10
    ear_position_x = 75  # Side of head
    ear_position_z = 20  # Height
    ear_position_y = -10  # Slightly back
    
    # Left ear
    left_ear = Box(extents=[ear_depth, ear_width, ear_height]).to_mesh()
    left_ear.apply_translation([ear_position_x, ear_position_y, ear_position_z])
    meshes.append(left_ear)
    
    # Right ear
    right_ear = Box(extents=[ear_depth, ear_width, ear_height]).to_mesh()
    right_ear.apply_translation([-ear_position_x, ear_position_y, ear_position_z])
    meshes.append(right_ear)
    
    # Jaw (lower face)
    jaw = Sphere(radius=60, subdivisions=2).to_mesh()
    jaw.apply_scale([0.9, 0.8, 0.7])
    jaw.apply_translation([0, 20, -30])
    meshes.append(jaw)
    
    # Forehead bulge
    forehead = Sphere(radius=70, subdivisions=2).to_mesh()
    forehead.apply_scale([1.0, 0.6, 0.8])
    forehead.apply_translation([0, 30, 60])
    meshes.append(forehead)
    
    # Combine all meshes
    combined = trimesh.util.concatenate(meshes)
    
    # Convert from mm to meters for consistency with glasses frames
    combined.apply_scale(0.001)
    
    # Rotate so neck points down along -Z axis and face points forward along +Y
    # Currently: eyes are at high Z, neck at low Z, face forward is +Y
    # This is already correct, but let's verify orientation
    # Head should be: X=left/right, Y=front/back, Z=up/down with neck at bottom
    
    # Center the model
    combined.vertices -= combined.centroid
    
    # Export
    combined.export(output_path)
    
    print(f"Created test head: {output_path}")
    print(f"Vertices: {len(combined.vertices):,}")
    print(f"Faces: {len(combined.faces):,}")
    print(f"Bounds: {combined.bounds}")
    print(f"Extents (X,Y,Z): {combined.extents}")
    print(f"\nOrientation:")
    print(f"  X-axis: Left(-) to Right(+)")
    print(f"  Y-axis: Back(-) to Front(+) [face forward]")
    print(f"  Z-axis: Bottom(-) to Top(+) [neck to head]")
    print(f"\nKey feature positions (approximate):")
    print(f"  Eye separation: {eye_separation}mm -> {eye_separation * 0.001}m")
    print(f"  Eye height: {eye_height}mm above center")
    print(f"  Ear positions: ±{ear_position_x}mm from center")
    
    return output_path

if __name__ == '__main__':
    create_test_head('test_head.stl')
    print("\n✓ Test head model generated successfully!")
    print("You can now upload 'test_head.stl' to the web application.")

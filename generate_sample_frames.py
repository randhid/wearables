"""
Generate a sample glasses frame model
This creates a basic glasses frame in STL format
"""
import numpy as np
import trimesh
from trimesh.primitives import Box, Cylinder
import os

def create_default_glasses_frame(output_path='models/default_frame.stl'):
    """
    Create a simple glasses frame model
    Typical dimensions (in mm):
    - Eye distance: 63mm
    - Lens width: 50mm
    - Lens height: 40mm
    - Bridge width: 18mm
    - Temple length: 140mm
    """
    
    meshes = []
    
    # Parameters (in mm, will be scaled)
    lens_width = 50
    lens_height = 40
    lens_depth = 5
    bridge_width = 18
    temple_length = 140
    temple_height = 35  # Height of temple at hinge
    frame_thickness = 2
    
    # Create left lens rim (as a torus/ring)
    left_lens_center = np.array([-bridge_width/2 - lens_width/2, 0, 0])
    right_lens_center = np.array([bridge_width/2 + lens_width/2, 0, 0])
    
    # Create lens frames using boxes to form rectangles
    def create_lens_frame(center):
        # Top bar
        top = Box(extents=[lens_width, frame_thickness, frame_thickness])
        top.apply_translation(center + np.array([0, lens_height/2, 0]))
        
        # Bottom bar
        bottom = Box(extents=[lens_width, frame_thickness, frame_thickness])
        bottom.apply_translation(center + np.array([0, -lens_height/2, 0]))
        
        # Left bar
        left = Box(extents=[frame_thickness, lens_height, frame_thickness])
        left.apply_translation(center + np.array([-lens_width/2, 0, 0]))
        
        # Right bar
        right = Box(extents=[frame_thickness, lens_height, frame_thickness])
        right.apply_translation(center + np.array([lens_width/2, 0, 0]))
        
        return [top, bottom, left, right]
    
    # Add left lens frame
    meshes.extend(create_lens_frame(left_lens_center))
    
    # Add right lens frame
    meshes.extend(create_lens_frame(right_lens_center))
    
    # Bridge (nose piece)
    bridge = Cylinder(radius=frame_thickness/2, height=bridge_width, sections=8)
    bridge.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [0, 0, 1]))
    bridge.apply_translation(np.array([0, 0, 0]))
    meshes.append(bridge)
    
    # Left temple (arm)
    left_temple = Box(extents=[frame_thickness, frame_thickness, temple_length])
    left_temple_start = left_lens_center + np.array([-lens_width/2, 0, 0])
    left_temple.apply_translation(left_temple_start + np.array([0, 0, -temple_length/2]))
    meshes.append(left_temple)
    
    # Right temple (arm)
    right_temple = Box(extents=[frame_thickness, frame_thickness, temple_length])
    right_temple_start = right_lens_center + np.array([lens_width/2, 0, 0])
    right_temple.apply_translation(right_temple_start + np.array([0, 0, -temple_length/2]))
    meshes.append(right_temple)
    
    # Combine all meshes
    combined = trimesh.util.concatenate(meshes)
    
    # Scale to meters (assuming input was in mm)
    combined.apply_scale(0.001)
    
    # Rotate 90 degrees around X axis so temples point backward along -Y
    # Current: temples along Z, lenses in XY plane
    # Needed: temples along Y, lenses in XZ plane (vertical)
    rotation_matrix = trimesh.transformations.rotation_matrix(
        angle=np.pi/2,  # 90 degrees
        direction=[1, 0, 0],  # around X axis
        point=[0, 0, 0]
    )
    combined.apply_transform(rotation_matrix)
    
    # Ensure output directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    # Export
    combined.export(output_path)
    print(f"Created glasses frame: {output_path}")
    print(f"Vertices: {len(combined.vertices)}, Faces: {len(combined.faces)}")
    
    return output_path

def create_round_glasses_frame(output_path='models/round_frame.stl'):
    """Create round/circular glasses frames"""
    meshes = []
    
    # Parameters
    lens_radius = 22  # mm
    bridge_width = 18
    temple_length = 140
    frame_thickness = 2
    
    # Create left lens (torus)
    left_center = np.array([-bridge_width/2 - lens_radius, 0, 0])
    right_center = np.array([bridge_width/2 + lens_radius, 0, 0])
    
    # Approximate circles with cylinders arranged in a ring
    def create_circular_frame(center, radius):
        segments = 24
        circle_meshes = []
        for i in range(segments):
            angle = 2 * np.pi * i / segments
            x = center[0] + radius * np.cos(angle)
            y = center[1] + radius * np.sin(angle)
            
            segment = Cylinder(radius=frame_thickness/2, height=frame_thickness*2, sections=6)
            segment.apply_translation([x, y, center[2]])
            circle_meshes.append(segment)
        
        return circle_meshes
    
    # Add lens frames
    meshes.extend(create_circular_frame(left_center, lens_radius))
    meshes.extend(create_circular_frame(right_center, lens_radius))
    
    # Bridge
    bridge = Cylinder(radius=frame_thickness/2, height=bridge_width, sections=8)
    bridge.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2, [0, 0, 1]))
    meshes.append(bridge)
    
    # Temples
    left_temple = Box(extents=[frame_thickness, frame_thickness, temple_length])
    left_temple.apply_translation(left_center + np.array([-lens_radius, 0, -temple_length/2]))
    meshes.append(left_temple)
    
    right_temple = Box(extents=[frame_thickness, frame_thickness, temple_length])
    right_temple.apply_translation(right_center + np.array([lens_radius, 0, -temple_length/2]))
    meshes.append(right_temple)
    
    # Combine and export
    combined = trimesh.util.concatenate(meshes)
    combined.apply_scale(0.001)
    
    # Rotate 90 degrees around X axis so temples point backward along -Y
    rotation_matrix = trimesh.transformations.rotation_matrix(
        angle=np.pi/2,  # 90 degrees
        direction=[1, 0, 0],  # around X axis
        point=[0, 0, 0]
    )
    combined.apply_transform(rotation_matrix)
    
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    combined.export(output_path)
    print(f"Created round glasses frame: {output_path}")
    
    return output_path

if __name__ == '__main__':
    # Generate sample frames
    create_default_glasses_frame()
    create_round_glasses_frame()
    print("Sample glasses frames generated successfully!")

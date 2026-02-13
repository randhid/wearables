"""
3D mesh loader supporting multiple formats using FreeCAD
"""
import os
import sys
import numpy as np

def load_mesh(filepath):
    """
    Load a 3D mesh file using FreeCAD's import capabilities
    Supports: STL, OBJ, STEP, IGES
    
    Args:
        filepath: Path to the 3D file
        
    Returns:
        dict: Mesh data with vertices and faces
    """
    try:
        # Try to import FreeCAD
        try:
            import FreeCAD
            import Part
            import Mesh
        except ImportError:
            # If FreeCAD is not in Python path, try common installation paths
            freecad_paths = [
                '/usr/lib/freecad/lib',
                '/usr/lib/freecad-python3/lib',
                '/usr/local/lib/freecad/lib',
                '/Applications/FreeCAD.app/Contents/Resources/lib'
            ]
            
            for path in freecad_paths:
                if os.path.exists(path) and path not in sys.path:
                    sys.path.append(path)
            
            import FreeCAD
            import Part
            import Mesh
        
        ext = os.path.splitext(filepath)[1].lower()
        
        # Create a new document
        doc = FreeCAD.newDocument("TempDoc")
        
        if ext in ['.stl']:
            # Import STL mesh
            Mesh.insert(filepath, doc.Name)
            mesh_obj = doc.ActiveObject
            
            # Convert to numpy arrays
            vertices = np.array([[p.x, p.y, p.z] for p in mesh_obj.Mesh.Points])
            faces = np.array(mesh_obj.Mesh.Topology[1])
            
        elif ext in ['.obj']:
            # Import OBJ
            Mesh.insert(filepath, doc.Name)
            mesh_obj = doc.ActiveObject
            
            vertices = np.array([[p.x, p.y, p.z] for p in mesh_obj.Mesh.Points])
            faces = np.array(mesh_obj.Mesh.Topology[1])
            
        elif ext in ['.step', '.stp']:
            # Import STEP file
            Part.insert(filepath, doc.Name)
            part_obj = doc.ActiveObject
            
            # Tessellate the shape to get mesh
            shape = part_obj.Shape
            mesh = shape.tessellate(0.1)  # tolerance
            vertices = np.array(mesh[0])
            faces = np.array(mesh[1])
            
        elif ext in ['.iges', '.igs']:
            # Import IGES file
            Part.insert(filepath, doc.Name)
            part_obj = doc.ActiveObject
            
            # Tessellate the shape
            shape = part_obj.Shape
            mesh = shape.tessellate(0.1)
            vertices = np.array(mesh[0])
            faces = np.array(mesh[1])
            
        else:
            raise ValueError(f"Unsupported file format: {ext}")
        
        # Close the document
        FreeCAD.closeDocument(doc.Name)
        
        return {
            'vertices': vertices,
            'faces': faces,
            'filepath': filepath
        }
        
    except Exception as e:
        # Fallback to trimesh for simpler formats
        print(f"FreeCAD loading failed, falling back to trimesh: {e}")
        import trimesh
        
        mesh = trimesh.load(filepath, force='mesh')
        
        return {
            'vertices': np.array(mesh.vertices),
            'faces': np.array(mesh.faces),
            'filepath': filepath
        }

def export_mesh(vertices, faces, output_path, format='stl'):
    """
    Export mesh data to file
    
    Args:
        vertices: Numpy array of vertices
        faces: Numpy array of faces
        output_path: Output file path
        format: Output format ('stl', 'obj', etc.)
    """
    import trimesh
    
    mesh = trimesh.Trimesh(vertices=vertices, faces=faces)
    mesh.export(output_path)
    
    return output_path

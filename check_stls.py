"""
Test script to verify STL files and check fitting
"""
import trimesh
import sys

def check_stl(filepath):
    """Check if STL file is valid and has geometry"""
    try:
        mesh = trimesh.load(filepath)
        print(f"\n{filepath}")
        print("=" * 60)
        print(f"Valid: Yes")
        print(f"Vertices: {len(mesh.vertices):,}")
        print(f"Faces: {len(mesh.faces):,}")
        print(f"Bounds: {mesh.bounds}")
        print(f"Center: {mesh.centroid}")
        print(f"Extents: {mesh.extents}")
        return True
    except Exception as e:
        print(f"\n{filepath}")
        print("=" * 60)
        print(f"Valid: No")
        print(f"Error: {e}")
        return False

if __name__ == '__main__':
    import glob
    
    print("\n" + "="*60)
    print("Checking Test Head")
    print("="*60)
    check_stl('test_head.stl')
    
    print("\n" + "="*60)
    print("Checking Glasses Frames")
    print("="*60)
    for frame in glob.glob('models/*.stl'):
        check_stl(frame)
    
    print("\n" + "="*60)
    print("Checking Fitted Glasses")
    print("="*60)
    outputs = glob.glob('outputs/*.stl')
    if outputs:
        for output in outputs[-3:]:  # Last 3 outputs
            check_stl(output)
    else:
        print("No output files found")

"""
Quick test script to verify the application components
"""
import sys
import os

def test_imports():
    """Test that all required modules can be imported"""
    print("Testing imports...")
    
    try:
        import flask
        print("✓ Flask")
    except ImportError:
        print("✗ Flask - run: pip install flask")
        return False
    
    try:
        import numpy
        print("✓ NumPy")
    except ImportError:
        print("✗ NumPy - run: pip install numpy")
        return False
    
    try:
        import trimesh
        print("✓ Trimesh")
    except ImportError:
        print("✗ Trimesh - run: pip install trimesh")
        return False
    
    try:
        import scipy
        print("✓ SciPy")
    except ImportError:
        print("✗ SciPy - run: pip install scipy")
        return False
    
    # FreeCAD is optional
    try:
        import FreeCAD
        print("✓ FreeCAD")
    except ImportError:
        print("⚠ FreeCAD not found (optional, but recommended)")
        print("  Install from: https://www.freecad.org/downloads.php")
    
    return True

def test_directories():
    """Test that required directories exist"""
    print("\nTesting directories...")
    
    dirs = ['uploads', 'outputs', 'models', 'templates', 'static/js', 'freecad_integration', 'facial_detection']
    
    for directory in dirs:
        if os.path.exists(directory):
            print(f"✓ {directory}")
        else:
            print(f"✗ {directory} - missing!")
            return False
    
    return True

def test_modules():
    """Test custom modules"""
    print("\nTesting custom modules...")
    
    try:
        from freecad_integration.mesh_loader import load_mesh
        print("✓ mesh_loader module")
    except ImportError as e:
        print(f"✗ mesh_loader module - {e}")
        return False
    
    try:
        from freecad_integration.glasses_fitter import GlassesFitter
        print("✓ glasses_fitter module")
    except ImportError as e:
        print(f"✗ glasses_fitter module - {e}")
        return False
    
    try:
        from facial_detection.landmark_detector import FacialLandmarkDetector
        print("✓ landmark_detector module")
    except ImportError as e:
        print(f"✗ landmark_detector module - {e}")
        return False
    
    return True

def test_sample_generation():
    """Test sample frame generation"""
    print("\nTesting sample frame generation...")
    
    try:
        from generate_sample_frames import create_default_glasses_frame
        
        if not os.path.exists('models/default_frame.stl'):
            print("Generating default frame...")
            create_default_glasses_frame()
        
        if os.path.exists('models/default_frame.stl'):
            print("✓ Sample frames available")
            return True
        else:
            print("✗ Failed to generate sample frames")
            return False
    except Exception as e:
        print(f"✗ Error generating samples: {e}")
        return False

def main():
    print("="*50)
    print("3D Glasses Fitting Application - System Test")
    print("="*50)
    print()
    
    tests = [
        ("Imports", test_imports),
        ("Directories", test_directories),
        ("Custom Modules", test_modules),
        ("Sample Generation", test_sample_generation)
    ]
    
    results = []
    for name, test_func in tests:
        result = test_func()
        results.append((name, result))
        print()
    
    print("="*50)
    print("Test Summary")
    print("="*50)
    
    all_passed = True
    for name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {name}")
        if not result:
            all_passed = False
    
    print()
    if all_passed:
        print("All tests passed! You can start the application with:")
        print("  python app.py")
    else:
        print("Some tests failed. Please fix the issues above.")
        print("Run: pip install -r requirements.txt")
    
    return all_passed

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)

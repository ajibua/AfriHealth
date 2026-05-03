"""
Test script to verify AfriHealth setup and dependencies.
"""

import sys

def test_imports():
    """Test if all required packages are installed"""
    print("Testing package imports...")
    
    packages = {
        'streamlit': 'Streamlit',
        'ibm_watsonx_ai': 'IBM watsonx.ai SDK',
        'dotenv': 'python-dotenv',
        'fpdf': 'fpdf2'
    }
    
    failed = []
    
    for package, name in packages.items():
        try:
            __import__(package)
            print(f"{name} - OK")
        except ImportError:
            print(f"{name} - NOT FOUND")
            failed.append(name)
    
    if failed:
        print(f"\nMissing packages: {', '.join(failed)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("\nAll packages installed successfully!")
    return True


def test_env_file():
    """Test if .env file is configured"""
    print("\nTesting environment configuration...")
    
    try:
        from dotenv import load_dotenv
        import os
        
        load_dotenv()
        
        api_key = os.getenv('WATSONX_API_KEY')
        project_id = os.getenv('WATSONX_PROJECT_ID')
        url = os.getenv('WATSONX_URL')
        
        if not api_key or api_key == 'your_ibm_cloud_api_key':
            print("WATSONX_API_KEY not configured in .env")
            return False
        
        if not project_id or project_id == 'your_project_id':
            print("WATSONX_PROJECT_ID not configured in .env")
            return False
        
        print("Environment variables configured")
        print(f"   API Key: {api_key[:10]}...")
        print(f"   Project ID: {project_id[:10]}...")
        print(f"   URL: {url}")
        
        return True
        
    except Exception as e:
        print(f"Error checking environment: {str(e)}")
        return False


def test_watsonx_connection():
    """Test connection to watsonx.ai"""
    print("\nTesting watsonx.ai connection...")
    
    try:
        from watsonx_client import WatsonxClient
        
        client = WatsonxClient()
        
        if client.test_connection():
            print("Successfully connected to watsonx.ai")
            return True
        else:
            print("Failed to connect to watsonx.ai")
            return False
            
    except Exception as e:
        print(f"Connection error: {str(e)}")
        return False


def main():
    """Run all tests"""
    print("=" * 60)
    print("AfriHealth Setup Verification")
    print("=" * 60)
    
    results = []
    
    # Test imports
    results.append(test_imports())
    
    # Test environment
    results.append(test_env_file())
    
    # Test watsonx connection (only if previous tests passed)
    if all(results):
        results.append(test_watsonx_connection())
    
    print("\n" + "=" * 60)
    if all(results):
        print("ALL TESTS PASSED!")
        print("\nYou can now run the application:")
        print("   streamlit run app.py")
    else:
        print("SOME TESTS FAILED")
        print("\nPlease fix the issues above before running the application.")
    print("=" * 60)


if __name__ == "__main__":
    main()

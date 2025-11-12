"""Verify that the environment is set up correctly"""
import sys
import subprocess

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print(f"❌ Python 3.8+ required. Found: {version.major}.{version.minor}")
        return False
    print(f"✅ Python {version.major}.{version.minor}.{version.micro}")
    return True

def check_package(package_name, import_name=None):
    """Check if a package is installed"""
    if import_name is None:
        import_name = package_name
    
    try:
        __import__(import_name)
        print(f"✅ {package_name} installed")
        return True
    except ImportError:
        print(f"❌ {package_name} not installed")
        return False

def check_playwright_browsers():
    """Check if Playwright browsers are installed"""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
                browser.close()
                print("✅ Playwright Chromium browser available")
                return True
            except Exception as e:
                print(f"❌ Playwright browser not installed: {e}")
                print("   Run: playwright install chromium")
                return False
    except Exception as e:
        print(f"❌ Playwright check failed: {e}")
        return False

def main():
    """Run all checks"""
    print("=" * 60)
    print("Environment Setup Verification")
    print("=" * 60)
    print()
    
    checks = []
    
    print("Python Version:")
    checks.append(check_python_version())
    print()
    
    print("Required Packages:")
    checks.append(check_package("flask", "flask"))
    checks.append(check_package("flask-cors", "flask_cors"))
    checks.append(check_package("playwright", "playwright"))
    checks.append(check_package("pytest", "pytest"))
    print()
    
    print("Playwright Browsers:")
    checks.append(check_playwright_browsers())
    print()
    
    print("=" * 60)
    if all(checks):
        print("✅ All checks passed! Ready to run experiments.")
        return 0
    else:
        print("❌ Some checks failed. Please install missing dependencies.")
        print()
        print("Install dependencies:")
        print("  pip install -r project_a/requirements.txt")
        print("  playwright install chromium")
        return 1

if __name__ == '__main__':
    sys.exit(main())


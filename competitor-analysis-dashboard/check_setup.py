#!/usr/bin/env python3
"""
Setup Validation Script
Checks if the dashboard is ready to run
"""

import sys
import os
from pathlib import Path

def check_python_version():
    """Check if Python version is 3.8+"""
    version = sys.version_info
    if version.major == 3 and version.minor >= 8:
        print("✅ Python version OK:", f"{version.major}.{version.minor}.{version.micro}")
        return True
    else:
        print("❌ Python version too old:", f"{version.major}.{version.minor}.{version.micro}")
        print("   Please install Python 3.8 or higher")
        return False

def check_dependencies():
    """Check if required packages are installed"""
    required = ['streamlit', 'anthropic', 'beautifulsoup4', 'requests',
                'pandas', 'plotly', 'yaml', 'dotenv']

    missing = []
    for package in required:
        try:
            if package == 'yaml':
                __import__('yaml')
            elif package == 'dotenv':
                __import__('dotenv')
            elif package == 'beautifulsoup4':
                __import__('bs4')
            else:
                __import__(package)
            print(f"✅ {package} installed")
        except ImportError:
            print(f"❌ {package} NOT installed")
            missing.append(package)

    if missing:
        print("\n⚠️  Missing packages detected!")
        print("Run: pip install -r requirements.txt")
        return False
    return True

def check_env_file():
    """Check if .env file exists and has API key"""
    env_path = Path('.env')

    if not env_path.exists():
        print("❌ .env file not found")
        print("   Run: cp .env.example .env")
        print("   Then add your ANTHROPIC_API_KEY")
        return False

    print("✅ .env file exists")

    # Check if API key is set
    with open(env_path, 'r') as f:
        content = f.read()
        if 'ANTHROPIC_API_KEY=sk-ant-' in content or 'ANTHROPIC_API_KEY=your' in content:
            if 'your_api_key_here' in content:
                print("⚠️  API key not set in .env file")
                print("   Please replace 'your_api_key_here' with your actual key")
                return False
            else:
                print("✅ API key appears to be set")
                return True
        else:
            print("⚠️  API key format doesn't look right")
            print("   Make sure it starts with: ANTHROPIC_API_KEY=sk-ant-")
            return False

def check_directories():
    """Check if required directories exist"""
    dirs = ['config', 'data', 'src', 'pages']

    all_ok = True
    for dir_name in dirs:
        if Path(dir_name).exists():
            print(f"✅ {dir_name}/ directory exists")
        else:
            print(f"❌ {dir_name}/ directory missing")
            all_ok = False

    return all_ok

def check_config():
    """Check if config file exists and is valid"""
    config_path = Path('config/config.yaml')

    if not config_path.exists():
        print("❌ config.yaml not found")
        return False

    print("✅ config.yaml exists")

    try:
        import yaml
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)

        if 'competitors' in config and len(config['competitors']) > 0:
            print(f"✅ {len(config['competitors'])} competitors configured")
        else:
            print("⚠️  No competitors configured")

        return True
    except Exception as e:
        print(f"❌ Error reading config: {e}")
        return False

def main():
    """Run all checks"""
    print("🔍 Checking Competitor Analysis Dashboard Setup...\n")

    checks = [
        ("Python Version", check_python_version),
        ("Dependencies", check_dependencies),
        ("Environment File", check_env_file),
        ("Directories", check_directories),
        ("Configuration", check_config),
    ]

    results = []
    for name, check_func in checks:
        print(f"\n--- {name} ---")
        results.append(check_func())

    print("\n" + "="*50)
    print("SUMMARY")
    print("="*50)

    if all(results):
        print("✅ All checks passed!")
        print("\n🚀 You're ready to run the dashboard!")
        print("\nRun: streamlit run dashboard.py")
        print("Or:  ./run_dashboard.sh (Mac/Linux)")
        print("Or:  run_dashboard.bat (Windows)")
    else:
        print("❌ Some checks failed")
        print("\nPlease fix the issues above and run this script again.")
        print("\nFor help, see README.md or QUICKSTART.md")
        sys.exit(1)

if __name__ == "__main__":
    main()

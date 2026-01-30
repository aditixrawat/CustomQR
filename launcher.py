#!/usr/bin/env python3
"""
QR Code Generator Launcher
Choose between desktop GUI or web interface
"""

import sys
import subprocess
import webbrowser
import time
import threading
import os

def run_desktop_app():
    """Run the desktop GUI application"""
    try:
        print("🚀 Starting Desktop QR Code Generator...")
        subprocess.run([sys.executable, "qr_code_generator.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"❌ Error running desktop app: {e}")
    except FileNotFoundError:
        print("❌ qr_code_generator.py not found!")

def run_web_app():
    """Run the web application"""
    try:
        print("🌐 Starting Web QR Code Generator...")
        print("📱 Web interface will be available at: http://localhost:5000")
        
        # Start Flask app in a separate thread
        def start_flask():
            subprocess.run([sys.executable, "app.py"])
        
        flask_thread = threading.Thread(target=start_flask, daemon=True)
        flask_thread.start()
        
        # Wait a moment for Flask to start
        time.sleep(2)
        
        # Open browser
        webbrowser.open("http://localhost:5000")
        
        print("✅ Web interface opened in your browser!")
        print("🔄 Press Ctrl+C to stop the server")
        
        # Keep the main thread alive
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Shutting down web server...")
            
    except FileNotFoundError:
        print("❌ app.py not found!")
    except Exception as e:
        print(f"❌ Error running web app: {e}")

def show_menu():
    """Display the main menu"""
    print("\n" + "="*50)
    print("🎯 QR Code Generator Pro - Launcher")
    print("="*50)
    print("Choose your preferred interface:")
    print()
    print("1. 🖥️  Desktop GUI (tkinter)")
    print("   • Native desktop application")
    print("   • Offline functionality")
    print("   • Rich customization options")
    print()
    print("2. 🌐 Web Interface (Flask)")
    print("   • Modern responsive design")
    print("   • Accessible from any device")
    print("   • Shareable via URL")
    print()
    print("3. 📖 View API Documentation")
    print("4. ❌ Exit")
    print("="*50)

def show_api_docs():
    """Show API documentation"""
    print("\n" + "="*60)
    print("📚 QR Code Generator API Documentation")
    print("="*60)
    print()
    print("🔗 Endpoints:")
    print("  GET  /           - Web interface")
    print("  POST /generate_qr - Generate QR code")
    print("  GET  /api        - API information")
    print()
    print("📝 Generate QR Code (POST /generate_qr):")
    print("  Content-Type: application/json")
    print()
    print("  Required parameters:")
    print("    • url: string - URL or text to encode")
    print()
    print("  Optional parameters:")
    print("    • color: string - QR code color (hex, default: #000000)")
    print("    • bgColor: string - Background color (hex, default: #FFFFFF)")
    print("    • size: string - Size: small|medium|large|xlarge (default: medium)")
    print("    • errorCorrection: string - Level: L|M|Q|H (default: H)")
    print()
    print("📋 Example request:")
    print("""
    {
        "url": "https://example.com",
        "color": "#FF0000",
        "bgColor": "#FFFFFF",
        "size": "large",
        "errorCorrection": "H"
    }
    """)
    print("📋 Example response:")
    print("  Content-Type: image/png")
    print("  Returns: PNG image file")
    print()
    print("🔧 Error responses:")
    print("  400 - Bad request (invalid parameters)")
    print("  500 - Server error")
    print("="*60)

def main():
    """Main launcher function"""
    while True:
        show_menu()
        
        try:
            choice = input("\n🎯 Enter your choice (1-4): ").strip()
            
            if choice == "1":
                run_desktop_app()
                break
            elif choice == "2":
                run_web_app()
                break
            elif choice == "3":
                show_api_docs()
                input("\n⏸️  Press Enter to continue...")
            elif choice == "4":
                print("👋 Goodbye!")
                break
            else:
                print("❌ Invalid choice. Please enter 1, 2, 3, or 4.")
                
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()

# QR Code Generator Pro 🎯

A modern, feature-rich QR code generator with both desktop and web interfaces. Create beautiful, customizable QR codes with advanced styling options.

## ✨ Features

### 🖥️ Desktop Application (tkinter)
- **Modern UI**: Clean, professional interface with ttkbootstrap styling
- **Custom Colors**: Choose any color for QR code and background
- **Multiple Sizes**: Small, Medium, Large, and Extra Large options
- **Error Correction**: Adjustable error correction levels (Low to Highest)
- **Real-time Preview**: See your QR code as you create it
- **Easy Export**: Save QR codes in high quality PNG format
- **URL Validation**: Automatic URL formatting and validation

### 🌐 Web Application (Flask)
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Modern Interface**: Beautiful gradient design with smooth animations
- **Interactive Color Pickers**: Visual color selection with hex input
- **Live Preview**: Real-time QR code generation and display
- **Download & Share**: Easy download and sharing capabilities
- **Statistics Tracking**: Track generated codes and downloads
- **API Access**: RESTful API for programmatic access

## 🚀 Quick Start

### Option 1: Use the Launcher (Recommended)
```bash
python launcher.py
```
Choose between desktop GUI or web interface!

### Option 2: Run Individual Applications

#### Desktop Application
```bash
python qr_code_generator.py
```

#### Web Application
```bash
python app.py
```
Then open http://localhost:5000 in your browser.

## 📦 Installation

1. **Clone or download** this repository
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

## 🎨 Customization Options

### Colors
- **QR Code Color**: Any hex color (e.g., #FF0000 for red)
- **Background Color**: Any hex color (e.g., #FFFFFF for white)

### Sizes
- **Small**: 150x150 pixels (box_size: 3, border: 2)
- **Medium**: 250x250 pixels (box_size: 5, border: 3)
- **Large**: 400x400 pixels (box_size: 8, border: 4)
- **Extra Large**: 600x600 pixels (box_size: 12, border: 5)

### Error Correction Levels
- **Low (~7%)**: Minimal error correction
- **Medium (~15%)**: Standard error correction
- **High (~25%)**: Good error correction
- **Highest (~30%)**: Maximum error correction

## 🔧 API Usage

### Generate QR Code
```bash
curl -X POST http://localhost:5000/generate_qr \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com",
    "color": "#FF0000",
    "bgColor": "#FFFFFF",
    "size": "large",
    "errorCorrection": "H"
  }'
```

### API Documentation
Visit http://localhost:5000/api for complete API documentation.

## 📱 Supported URL Types

- **Web URLs**: https://example.com, www.google.com
- **Email**: mailto:user@example.com
- **Phone**: tel:+1234567890
- **SMS**: sms:+1234567890
- **Plain Text**: Any text content

## 🛠️ Technical Details

### Desktop Application
- **Framework**: tkinter with ttkbootstrap
- **QR Library**: qrcode (Python)
- **Image Processing**: Pillow (PIL)
- **Theme**: Superhero dark theme

### Web Application
- **Backend**: Flask (Python)
- **Frontend**: HTML5, CSS3, JavaScript
- **Styling**: Bootstrap 5 + Custom CSS
- **Icons**: Font Awesome 6

### Dependencies
- `flask` - Web framework
- `qrcode` - QR code generation
- `pillow` - Image processing
- `ttkbootstrap` - Modern tkinter styling
- `tkinter` - GUI framework (built-in)

## 🎯 Use Cases

- **Marketing**: Create branded QR codes for campaigns
- **Contact Sharing**: Generate vCard QR codes
- **WiFi Sharing**: Create WiFi connection QR codes
- **Event Management**: QR codes for tickets and check-ins
- **Documentation**: Link to online resources
- **Social Media**: Share profiles and content

## 🔄 Version History

### v2.0 (Current)
- ✨ Complete UI redesign
- 🌐 Added web interface
- 🎨 Enhanced customization options
- 📱 Responsive design
- 🔧 Improved API
- 🚀 Added launcher script

### v1.0
- 🖥️ Basic desktop GUI
- 🎨 Simple color customization
- 💾 Basic save functionality

## 📁 File Structure
```
CustomQR/
│
├── qr_code_generator.py   # Desktop GUI application
├── app.py                  # Flask web application
├── launcher.py            # Application launcher
├── templates/
│   └── index.html         # Web interface template
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## 🤝 Contributing

Feel free to submit issues, feature requests, or pull requests!

## 📄 License

This project is open source and available under the MIT License.

---

**Made with ❤️ for the community**
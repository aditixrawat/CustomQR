from flask import Flask, request, jsonify, send_file, render_template
import qrcode
from io import BytesIO
from PIL import Image, ImageDraw
import os
import uuid
import colorsys
import json
from datetime import datetime

app = Flask(__name__)

# Analytics storage (in production, use a proper database)
analytics_data = {
    'total_generated': 0,
    'total_scans': 0,
    'qr_codes': {},
    'popular_colors': {},
    'popular_sizes': {}
}

def create_gradient_colors(start_color, end_color, steps):
    """Create gradient colors for QR code"""
    # Convert hex to RGB
    start_rgb = tuple(int(start_color[i:i+2], 16) for i in (1, 3, 5))
    end_rgb = tuple(int(end_color[i:i+2], 16) for i in (1, 3, 5))
    
    # Convert to HSV for smoother gradients
    start_hsv = colorsys.rgb_to_hsv(*[x/255.0 for x in start_rgb])
    end_hsv = colorsys.rgb_to_hsv(*[x/255.0 for x in end_rgb])
    
    gradient_colors = []
    for i in range(steps):
        ratio = i / (steps - 1)
        h = start_hsv[0] + (end_hsv[0] - start_hsv[0]) * ratio
        s = start_hsv[1] + (end_hsv[1] - start_hsv[1]) * ratio
        v = start_hsv[2] + (end_hsv[2] - start_hsv[2]) * ratio
        
        rgb = colorsys.hsv_to_rgb(h, s, v)
        gradient_colors.append(tuple(int(x * 255) for x in rgb))
        
    return gradient_colors

def apply_gradient_effect(img, start_color, end_color):
    """Apply gradient effect to QR code"""
    gradient_colors = create_gradient_colors(start_color, end_color, 10)
    
    # Convert to RGBA for manipulation
    img = img.convert('RGBA')
    pixels = img.load()
    width, height = img.size
    
    # Apply gradient to black pixels
    for y in range(height):
        for x in range(width):
            if pixels[x, y][0] < 128:  # Black pixel
                # Calculate gradient position
                gradient_pos = int((x + y) / (width + height) * len(gradient_colors))
                gradient_pos = min(gradient_pos, len(gradient_colors) - 1)
                
                # Apply gradient color
                gradient_color = gradient_colors[gradient_pos]
                pixels[x, y] = (*gradient_color, 255)
    
    return img.convert('RGB')

def apply_custom_pattern(img, pattern_type):
    """Apply custom patterns to QR code"""
    # Convert to RGBA for transparency support
    if img.mode != 'RGBA':
        img = img.convert('RGBA')
        
    draw = ImageDraw.Draw(img)
    width, height = img.size
    
    # Get QR code data to identify pattern areas
    pixels = img.load()
    
    # Apply pattern based on type
    if pattern_type == "circles":
        # Convert squares to circles
        for y in range(height):
            for x in range(width):
                if pixels[x, y][0] < 128:  # Black pixel
                    # Draw circle instead of square
                    draw.ellipse([x-1, y-1, x+1, y+1], fill=(0, 0, 0, 255))
                    
    elif pattern_type == "rounded":
        # Add rounded corners
        for y in range(height):
            for x in range(width):
                if pixels[x, y][0] < 128:  # Black pixel
                    # Create rounded rectangle effect
                    draw.rounded_rectangle([x-1, y-1, x+1, y+1], radius=2, fill=(0, 0, 0, 255))
                    
    elif pattern_type == "diamonds":
        # Convert to diamond shapes
        for y in range(height):
            for x in range(width):
                if pixels[x, y][0] < 128:  # Black pixel
                    # Draw diamond
                    points = [(x, y-1), (x+1, y), (x, y+1), (x-1, y)]
                    draw.polygon(points, fill=(0, 0, 0, 255))
    
    return img

def insert_logo_from_base64(qr_img, logo_base64, logo_size):
    """Insert logo from base64 data into QR code"""
    try:
        import base64
        from io import BytesIO
        
        # Decode base64 image
        logo_data = base64.b64decode(logo_base64.split(',')[1])
        logo = Image.open(BytesIO(logo_data))
        
        # Calculate logo size based on QR code size
        qr_width, qr_height = qr_img.size
        logo_ratio = {'small': 0.15, 'medium': 0.2, 'large': 0.25}
        logo_dimension = int(min(qr_width, qr_height) * logo_ratio.get(logo_size, 0.2))
        
        # Resize logo maintaining aspect ratio
        logo.thumbnail((logo_dimension, logo_dimension), Image.Resampling.LANCZOS)
        
        # Create white background for logo
        logo_bg = Image.new('RGB', (logo_dimension + 20, logo_dimension + 20), 'white')
        logo_bg.paste(logo, (10, 10))
        
        # Calculate position (center of QR code)
        x = (qr_width - logo_bg.width) // 2
        y = (qr_height - logo_bg.height) // 2
        
        # Paste logo onto QR code
        qr_img.paste(logo_bg, (x, y))
        
        return qr_img
        
    except Exception as e:
        print(f"Failed to insert logo: {str(e)}")
        return qr_img

@app.route('/generate_qr', methods=['POST'])
def generate_qr():
    """
    Advanced API endpoint to generate a QR code with custom styling.
    Expects a JSON payload with advanced options.
    Returns the QR code as a PNG image.
    """
    try:
        # Get JSON data from the request
        data = request.json
        url = data.get('url', None)
        fill_color = data.get('color', '#000000')
        bg_color = data.get('bgColor', '#FFFFFF')
        
        # Advanced options
        gradient_enabled = data.get('gradient', False)
        gradient_start = data.get('gradientStart', '#FF0000')
        gradient_end = data.get('gradientEnd', '#0000FF')
        custom_pattern = data.get('customPattern', False)
        pattern_type = data.get('patternType', 'circles')
        logo_enabled = data.get('logoEnabled', False)
        logo_size = data.get('logoSize', 'medium')
        logo_data = data.get('logoData', None)

        if not url:
            return jsonify({"error": "URL is required"}), 400

        # Validate URL format
        if not url.startswith(('http://', 'https://', 'mailto:', 'tel:', 'sms:')):
            if '.' in url and not url.startswith('www.'):
                url = 'https://' + url
            elif not url.startswith('www.'):
                url = 'https://www.' + url

        # Generate QR code with fixed settings
        qr = qrcode.QRCode(
            version=1,
            error_correction=qrcode.constants.ERROR_CORRECT_H,
            box_size=5,
            border=3,
        )
        qr.add_data(url)
        qr.make(fit=True)

        # Create the base QR code image
        qr_image = qr.make_image(fill_color=fill_color, back_color=bg_color)
        qr_image = qr_image.convert("RGB")
        
        # Apply gradient if enabled
        if gradient_enabled:
            qr_image = apply_gradient_effect(qr_image, gradient_start, gradient_end)
        
        # Apply custom pattern if enabled
        if custom_pattern:
            qr_image = apply_custom_pattern(qr_image, pattern_type)
        
        # Insert logo if enabled
        if logo_enabled and logo_data:
            qr_image = insert_logo_from_base64(qr_image, logo_data, logo_size)

        # Generate unique QR ID for analytics
        qr_id = str(uuid.uuid4())[:8]
        
        # Update analytics
        analytics_data['total_generated'] += 1
        analytics_data['popular_colors'][fill_color] = analytics_data['popular_colors'].get(fill_color, 0) + 1
        
        # Store QR code data
        analytics_data['qr_codes'][qr_id] = {
            'url': url,
            'created_at': datetime.now().isoformat(),
            'scans': 0,
            'options': data
        }

        # Save the image to a BytesIO stream
        buffer = BytesIO()
        qr_image.save(buffer, format="PNG")
        buffer.seek(0)

        # Return the QR code image as a file
        return send_file(buffer, mimetype='image/png', as_attachment=False, download_name=f'qrcode_{qr_id}.png')

    except ValueError as e:
        return jsonify({"error": f"Invalid color or data provided: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"error": f"Failed to generate QR code: {str(e)}"}), 500


@app.route('/')
def home():
    """
    Serve the main web interface.
    """
    return render_template('index.html')


@app.route('/analytics')
def get_analytics():
    """
    Get analytics data.
    """
    return jsonify(analytics_data)

@app.route('/track_scan/<qr_id>', methods=['POST'])
def track_scan(qr_id):
    """
    Track QR code scan for analytics.
    """
    if qr_id in analytics_data['qr_codes']:
        analytics_data['qr_codes'][qr_id]['scans'] += 1
        analytics_data['total_scans'] += 1
        return jsonify({"success": True, "scans": analytics_data['qr_codes'][qr_id]['scans']})
    return jsonify({"error": "QR code not found"}), 404

@app.route('/api')
def api_info():
    """
    Advanced API information endpoint.
    """
    return jsonify({
        "message": "QR Code Generator Pro API",
        "version": "3.0 - Advanced Edition",
        "features": [
            "Dark Mode UI",
            "Gradient Colors",
            "Custom Patterns",
            "Logo Insertion",
            "Analytics Tracking",
            "Social Sharing"
        ],
        "endpoints": {
            "POST /generate_qr": "Generate advanced QR code with custom styling",
            "GET /": "Modern web interface",
            "GET /api": "API information",
            "GET /analytics": "Get analytics data",
            "POST /track_scan/<qr_id>": "Track QR code scan"
        },
        "parameters": {
            "url": "Required - URL or text to encode",
            "color": "Optional - QR code color (hex format, default: #000000)",
            "bgColor": "Optional - Background color (hex format, default: #FFFFFF)",
            "gradient": "Optional - Enable gradient colors (boolean, default: false)",
            "gradientStart": "Optional - Gradient start color (hex format)",
            "gradientEnd": "Optional - Gradient end color (hex format)",
            "customPattern": "Optional - Enable custom patterns (boolean, default: false)",
            "patternType": "Optional - Pattern type: circles, squares, rounded, diamonds",
            "logoEnabled": "Optional - Enable logo insertion (boolean, default: false)",
            "logoSize": "Optional - Logo size: small, medium, large (default: medium)",
            "logoData": "Optional - Base64 encoded logo image data"
        }
    })


if __name__ == '__main__':
    app.run(debug=True)

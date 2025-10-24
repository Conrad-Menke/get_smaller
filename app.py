import os
import subprocess
from flask import Flask, render_template, request, send_file, jsonify
from werkzeug.utils import secure_filename
from PIL import Image
import io
import tempfile
import shutil

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 500 * 1024 * 1024  # 500MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['OUTPUT_FOLDER'] = 'outputs'

# Create necessary directories
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['OUTPUT_FOLDER'], exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {
    'image': {'png', 'jpg', 'jpeg', 'gif', 'bmp', 'webp'},
    'video': {'mp4', 'avi', 'mov', 'mkv', 'webm', 'flv'},
    'audio': {'mp3', 'wav', 'ogg', 'flac', 'm4a', 'aac'}
}

def allowed_file(filename, file_type):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS[file_type]

def get_file_type(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    for file_type, extensions in ALLOWED_EXTENSIONS.items():
        if ext in extensions:
            return file_type
    return None

def compress_image(input_path, output_path, quality_percent):
    """Compress image file based on quality percentage"""
    # Quality percent: 80% = high quality, 50% = medium, 25% = low
    # Convert to PIL quality (1-95 scale, where 95 is best)
    pil_quality = max(5, int(quality_percent * 0.95))

    with Image.open(input_path) as img:
        # Convert RGBA to RGB if saving as JPEG
        if img.mode in ('RGBA', 'LA', 'P'):
            if output_path.lower().endswith(('.jpg', '.jpeg')):
                rgb_img = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                rgb_img.paste(img, mask=img.split()[-1] if img.mode == 'RGBA' else None)
                img = rgb_img

        # Save with compression
        if output_path.lower().endswith('.png'):
            # PNG uses compression level 0-9
            compression_level = int((100 - quality_percent) / 11)
            img.save(output_path, 'PNG', optimize=True, compress_level=compression_level)
        else:
            img.save(output_path, quality=pil_quality, optimize=True)

    return output_path

def compress_video(input_path, output_path, quality_percent):
    """Compress video file using FFmpeg"""
    # CRF scale: 0 (lossless) to 51 (worst quality)
    # 80% -> CRF 23 (high quality)
    # 50% -> CRF 28 (medium quality)
    # 25% -> CRF 35 (low quality)

    if quality_percent >= 75:
        crf = 23
        preset = 'medium'
    elif quality_percent >= 40:
        crf = 28
        preset = 'fast'
    else:
        crf = 35
        preset = 'faster'

    cmd = [
        'ffmpeg',
        '-i', input_path,
        '-c:v', 'libx264',
        '-crf', str(crf),
        '-preset', preset,
        '-c:a', 'aac',
        '-b:a', '128k',
        '-movflags', '+faststart',
        '-y',
        output_path
    ]

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        return output_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Video compression failed: {e.stderr.decode()}")

def compress_audio(input_path, output_path, quality_percent):
    """Compress audio file using FFmpeg"""
    # Audio bitrate based on quality
    # 80% -> 192k (high quality)
    # 50% -> 128k (medium quality)
    # 25% -> 64k (low quality)

    if quality_percent >= 75:
        bitrate = '192k'
    elif quality_percent >= 40:
        bitrate = '128k'
    else:
        bitrate = '64k'

    cmd = [
        'ffmpeg',
        '-i', input_path,
        '-c:a', 'libmp3lame',
        '-b:a', bitrate,
        '-y',
        output_path
    ]

    # Force output to mp3 for consistency
    if not output_path.endswith('.mp3'):
        output_path = output_path.rsplit('.', 1)[0] + '.mp3'
        cmd[-1] = output_path

    try:
        subprocess.run(cmd, check=True, capture_output=True)
        return output_path
    except subprocess.CalledProcessError as e:
        raise Exception(f"Audio compression failed: {e.stderr.decode()}")

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/compress', methods=['POST'])
def compress_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    # Get compression quality
    try:
        quality = int(request.form.get('quality', 50))
        if quality < 1 or quality > 100:
            quality = 50
    except:
        quality = 50

    # Determine file type
    file_type = get_file_type(file.filename)
    if not file_type:
        return jsonify({'error': 'Unsupported file type'}), 400

    # Save uploaded file
    filename = secure_filename(file.filename)
    input_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(input_path)

    # Get original file size
    original_size = os.path.getsize(input_path)

    # Prepare output path
    output_filename = f"compressed_{filename}"
    output_path = os.path.join(app.config['OUTPUT_FOLDER'], output_filename)

    try:
        # Compress based on file type
        if file_type == 'image':
            compress_image(input_path, output_path, quality)
        elif file_type == 'video':
            compress_video(input_path, output_path, quality)
        elif file_type == 'audio':
            output_path = compress_audio(input_path, output_path, quality)
            output_filename = os.path.basename(output_path)

        # Get compressed file size
        compressed_size = os.path.getsize(output_path)
        reduction_percent = ((original_size - compressed_size) / original_size) * 100

        # Clean up input file
        os.remove(input_path)

        return jsonify({
            'success': True,
            'filename': output_filename,
            'original_size': original_size,
            'compressed_size': compressed_size,
            'reduction_percent': round(reduction_percent, 2)
        })

    except Exception as e:
        # Clean up on error
        if os.path.exists(input_path):
            os.remove(input_path)
        if os.path.exists(output_path):
            os.remove(output_path)

        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], secure_filename(filename))
    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found'}), 404

    return send_file(file_path, as_attachment=True, download_name=filename)

@app.route('/cleanup/<filename>', methods=['POST'])
def cleanup_file(filename):
    """Clean up downloaded file"""
    file_path = os.path.join(app.config['OUTPUT_FOLDER'], secure_filename(filename))
    if os.path.exists(file_path):
        os.remove(file_path)
    return jsonify({'success': True})

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

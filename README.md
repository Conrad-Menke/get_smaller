# Get Smaller - File Compression Service

A modern, easy-to-use web application for compressing images, videos, and audio files. Reduce your file sizes while maintaining quality control.

## Features

- **Multiple File Types Support**
  - Images: PNG, JPG, JPEG, GIF, BMP, WebP
  - Videos: MP4, AVI, MOV, MKV, WebM, FLV
  - Audio: MP3, WAV, OGG, FLAC, M4A, AAC

- **Flexible Compression Options**
  - Quick presets: 80% (High), 50% (Medium), 25% (Low)
  - Custom quality slider: 1-100%
  - Individual configuration for each file type

- **User-Friendly Interface**
  - Drag-and-drop file upload
  - Real-time progress tracking
  - Instant download of compressed files
  - Size reduction statistics

## Installation

### Prerequisites

1. **Python 3.8+** - [Download Python](https://www.python.org/downloads/)
2. **FFmpeg** - Required for video and audio compression

#### Installing FFmpeg:

**On Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install ffmpeg
```

**On macOS (with Homebrew):**
```bash
brew install ffmpeg
```

**On Windows:**
1. Download FFmpeg from [ffmpeg.org](https://ffmpeg.org/download.html)
2. Extract and add to PATH environment variable

### Setup

1. Clone the repository:
```bash
git clone <repository-url>
cd get_smaller
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Run the application:
```bash
python app.py
```

5. Open your browser and navigate to:
```
http://localhost:5000
```

## Usage

1. **Upload a File**
   - Click "Choose a file" or drag and drop
   - Supports files up to 500MB

2. **Select Compression Quality**
   - Choose a preset (80%, 50%, or 25%)
   - Or use the slider for custom quality

3. **Compress**
   - Click "Compress File"
   - Wait for processing (larger files take longer)

4. **Download**
   - View compression statistics
   - Download your compressed file
   - Compress another file if needed

## Compression Details

### Images
- Uses Pillow library for image processing
- JPEG: Quality-based compression (1-95 scale)
- PNG: Compression level optimization with lossless compression
- Maintains aspect ratio and metadata

### Videos
- Uses FFmpeg with H.264 codec
- 80%: CRF 23 (high quality, slower encoding)
- 50%: CRF 28 (balanced quality and size)
- 25%: CRF 35 (maximum compression)
- Audio transcoded to AAC 128k

### Audio
- Uses FFmpeg with MP3 encoding
- 80%: 192 kbps (high quality)
- 50%: 128 kbps (standard quality)
- 25%: 64 kbps (maximum compression)
- Output format: MP3

## File Size Limits

- Maximum upload size: 500MB
- Recommended for best performance: Under 100MB
- Large video files may take several minutes to process

## Project Structure

```
get_smaller/
├── app.py                 # Flask backend server
├── requirements.txt       # Python dependencies
├── README.md             # Documentation
├── templates/
│   └── index.html        # Main HTML page
├── static/
│   ├── css/
│   │   └── style.css     # Styling
│   └── js/
│       └── script.js     # Client-side logic
├── uploads/              # Temporary upload storage (auto-created)
└── outputs/              # Compressed files storage (auto-created)
```

## Tips for Best Results

- **Images**: Use 80% for photos, 50% for web images, 25% for thumbnails
- **Videos**: Higher quality settings take longer but preserve detail
- **Audio**: 128kbps is ideal for music, 64kbps for voice
- Test different quality settings to find your ideal balance

## Troubleshooting

**"FFmpeg not found" error:**
- Make sure FFmpeg is installed and in your PATH
- Test with: `ffmpeg -version`

**Upload fails:**
- Check file size (max 500MB)
- Ensure file type is supported
- Try a different browser

**Slow processing:**
- Large files take time (especially videos)
- Close other applications to free up resources
- Consider using a lower quality setting

## Security Note

- Files are temporarily stored during processing
- Uploaded files are deleted after compression
- Downloaded files are cleaned up automatically
- For production use, implement additional security measures

## Contributing

Contributions are welcome! Feel free to submit issues and pull requests.

## License

This project is open source and available under the MIT License.

## Credits

Built with:
- Flask - Web framework
- Pillow - Image processing
- FFmpeg - Video and audio processing
- Modern HTML5/CSS3/JavaScript

---

Made with care for making files smaller!

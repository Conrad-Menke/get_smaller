// State management
let selectedFile = null;
let currentQuality = 50;
let compressedFilename = null;

// DOM elements
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const clearFileBtn = document.getElementById('clearFile');
const compressBtn = document.getElementById('compressBtn');
const qualitySlider = document.getElementById('qualitySlider');
const qualityValue = document.getElementById('qualityValue');
const presetBtns = document.querySelectorAll('.preset-btn');
const progressSection = document.getElementById('progressSection');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const resultSection = document.getElementById('resultSection');
const originalSizeEl = document.getElementById('originalSize');
const compressedSizeEl = document.getElementById('compressedSize');
const reductionPercentEl = document.getElementById('reductionPercent');
const downloadBtn = document.getElementById('downloadBtn');
const newFileBtn = document.getElementById('newFileBtn');

// File input change handler
fileInput.addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (file) {
        selectedFile = file;
        displayFileInfo(file);
        compressBtn.disabled = false;
    }
});

// Display file information
function displayFileInfo(file) {
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    fileInfo.style.display = 'flex';
    document.querySelector('.file-input-wrapper').style.display = 'none';

    // Hide result if showing from previous compression
    resultSection.style.display = 'none';
}

// Clear file selection
clearFileBtn.addEventListener('click', () => {
    resetFileInput();
});

// Reset file input
function resetFileInput() {
    selectedFile = null;
    fileInput.value = '';
    fileInfo.style.display = 'none';
    document.querySelector('.file-input-wrapper').style.display = 'block';
    compressBtn.disabled = true;
    resultSection.style.display = 'none';
    progressSection.style.display = 'none';
}

// Quality slider handler
qualitySlider.addEventListener('input', (e) => {
    currentQuality = parseInt(e.target.value);
    qualityValue.textContent = currentQuality;

    // Remove active class from presets
    presetBtns.forEach(btn => btn.classList.remove('active'));
});

// Preset buttons handler
presetBtns.forEach(btn => {
    btn.addEventListener('click', () => {
        const quality = parseInt(btn.dataset.quality);
        currentQuality = quality;
        qualitySlider.value = quality;
        qualityValue.textContent = quality;

        // Update active state
        presetBtns.forEach(b => b.classList.remove('active'));
        btn.classList.add('active');
    });
});

// Compress button handler
compressBtn.addEventListener('click', async () => {
    if (!selectedFile) return;

    // Disable button and show progress
    compressBtn.disabled = true;
    progressSection.style.display = 'block';
    resultSection.style.display = 'none';
    progressFill.style.width = '0%';

    // Animate progress bar
    animateProgress();

    // Create form data
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('quality', currentQuality);

    try {
        const response = await fetch('/compress', {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (response.ok && data.success) {
            // Stop progress animation
            progressFill.style.width = '100%';

            // Show results
            setTimeout(() => {
                showResults(data);
            }, 500);
        } else {
            throw new Error(data.error || 'Compression failed');
        }
    } catch (error) {
        progressSection.style.display = 'none';
        alert('Error: ' + error.message);
        compressBtn.disabled = false;
    }
});

// Animate progress bar
function animateProgress() {
    let progress = 0;
    const interval = setInterval(() => {
        if (progress < 90) {
            progress += Math.random() * 15;
            if (progress > 90) progress = 90;
            progressFill.style.width = progress + '%';
        }
    }, 300);

    // Store interval ID to clear it later
    progressSection.dataset.intervalId = interval;
}

// Show compression results
function showResults(data) {
    // Clear progress interval
    const intervalId = progressSection.dataset.intervalId;
    if (intervalId) {
        clearInterval(parseInt(intervalId));
    }

    progressSection.style.display = 'none';
    resultSection.style.display = 'block';

    originalSizeEl.textContent = formatFileSize(data.original_size);
    compressedSizeEl.textContent = formatFileSize(data.compressed_size);
    reductionPercentEl.textContent = data.reduction_percent.toFixed(1) + '%';

    compressedFilename = data.filename;

    // Scroll to results
    resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

// Download button handler
downloadBtn.addEventListener('click', async () => {
    if (!compressedFilename) return;

    try {
        // Create a temporary link and trigger download
        const link = document.createElement('a');
        link.href = `/download/${compressedFilename}`;
        link.download = compressedFilename;
        document.body.appendChild(link);
        link.click();
        document.body.removeChild(link);

        // Clean up the file on server after a delay
        setTimeout(async () => {
            await fetch(`/cleanup/${compressedFilename}`, { method: 'POST' });
        }, 2000);
    } catch (error) {
        alert('Error downloading file: ' + error.message);
    }
});

// New file button handler
newFileBtn.addEventListener('click', () => {
    resetFileInput();
    compressBtn.disabled = false;
});

// Format file size helper
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';

    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));

    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Drag and drop support
const fileLabel = document.querySelector('.file-label');

fileLabel.addEventListener('dragover', (e) => {
    e.preventDefault();
    fileLabel.style.background = '#eef1ff';
    fileLabel.style.borderColor = '#764ba2';
});

fileLabel.addEventListener('dragleave', () => {
    fileLabel.style.background = '#f8f9ff';
    fileLabel.style.borderColor = '#667eea';
});

fileLabel.addEventListener('drop', (e) => {
    e.preventDefault();
    fileLabel.style.background = '#f8f9ff';
    fileLabel.style.borderColor = '#667eea';

    const files = e.dataTransfer.files;
    if (files.length > 0) {
        fileInput.files = files;
        const event = new Event('change');
        fileInput.dispatchEvent(event);
    }
});

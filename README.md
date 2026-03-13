# Matrix Multiplication Visualization

A beautiful web application that visualizes **2D linear matrix transformations** in real-time using 3Blue1Brown's iconic Manim animation engine.

## Features

- 🎨 **3b1b-style aesthetics** — Black background, cyan NumberPlane grid, colored basis vectors (î in yellow-green, ĵ in red)
- ⚡ **Smooth animations** — Watch matrices transform the coordinate grid in real-time
- 📊 **Support for 1×1, 2×2, and 3×3 matrices** — Automatically embedded to 2D for visualization
- 🎬 **Video output** — Renders smooth MP4 videos of transformations
- 🌐 **Web interface** — Clean, dark-themed UI for inputting matrices and viewing results
- 🔗 **Composition tracking** — Automatically computes and displays B × A

## Quick Start

### Prerequisites

- Python 3.8+
- FFmpeg (for video rendering)
- macOS, Linux, or Windows with a graphics stack

### Installation

1. **Clone and enter the repository:**
   ```bash
   cd Matrix\ Multiplication
   ```

2. **Create and activate a Python virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install --upgrade pip setuptools wheel
   pip install -r manim-master/requirements.txt
   ```

4. **Install FFmpeg (if not already installed):**
   ```bash
   # macOS
   brew install ffmpeg
   
   # Ubuntu/Debian
   sudo apt-get install ffmpeg
   
   # Windows (via Chocolatey)
   choco install ffmpeg
   ```

### Running the App

```bash
./.venv/bin/python server.py 8080
```

Then open **http://localhost:8080** in your browser.

**Default action:**
- Sidebar: Enter or modify matrices A and B
- Click "Render Transformation" to generate the animation
- Viewport: Watch the smooth grid deformation showing the transformation B × A

## Project Structure

```
Matrix Multiplication/
├── server.py               # HTTP server + /api/manim/render endpoint
├── app.js                  # Frontend logic (matrix input, API calls, playback)
├── index.html              # Main HTML page
├── styles.css              # Dark 3b1b-themed CSS
├── manim_bridge.py         # Manim scene generation & rendering orchestration
├── manim-master/           # 3Blue1Brown's modified Manim fork
├── renders/                # Output directory (videos/images)
├── .venv/                  # Python virtual environment
├── .gitignore              # Git ignore rules
└── README.md               # This file
```

## How It Works

1. **User Input:** Enter two square matrices (A and B) in the web UI
2. **API Call:** Frontend sends JSON to `POST /api/manim/render`
3. **Scene Generation:** `manim_bridge.py` generates a Manim Python scene file with:
   - Cyan NumberPlane grid
   - Green/red basis vector arrows (î/ĵ)
   - Matrix display overlays
   - Two-phase animation: A → B → B×A
4. **Rendering:** Subprocess spawns `manimlib` (3b1b's fork) in headless mode (`-w -q` flags)
5. **Video Output:** FFmpeg encodes the animation as MP4
6. **Response:** Server returns media path; frontend plays video in the viewport

## API Endpoints

### `POST /api/manim/render`

**Request body:**
```json
{
  "dimension": 2,
  "matrixA": [[1, 1], [0, 1]],
  "matrixB": [[0.8, -0.3], [0.4, 1.2]]
}
```

**Response (success):**
```json
{
  "ok": true,
  "mediaPath": "renders/matrix_preview.mp4",
  "mediaType": "video"
}
```

**Response (error):**
```json
{
  "ok": false,
  "error": "Error description"
}
```

## Static Files

The server serves static files from the workspace root:
- `/` → `index.html`
- `/app.js` → Application logic
- `/styles.css` → Styling
- `/renders/*` → Video/image outputs

## Technology Stack

- **Frontend:** Vanilla JavaScript, HTML5, CSS3
- **Backend:** Python 3 (ThreadingHTTPServer)
- **Animation:** ManimGL (3b1b's fork)
- **Video Encoding:** FFmpeg
- **Graphics:** ModernGL (OpenGL)

## Tips & Troubleshooting

### Rendering is slow
- The first render takes ~30–60 seconds as Manim compiles shaders
- Subsequent renders are faster (typically 20–40 seconds)

### Video not playing
- Ensure FFmpeg is installed: `ffmpeg -version`
- Check server logs for errors
- Fallback to PNG (last frame) if FFmpeg fails

### "ModernGL" or OpenGL errors
- On Linux headless servers, may need: `LIBGL_ALWAYS_SOFTWARE=1`
- On macOS, native CGL backend is used automatically

### Matrices not rendering correctly
- Ensure all values are finite numbers (not NaN or infinity)
- Matrices must be square (1×1, 2×2, or 3×3)

## Architecture Notes

- **Headless rendering:** Uses `moderngl.create_standalone_context()` for offscreen OpenGL
- **2D visualization:** All matrices embedded to 2×2 for the 2D scene
- **Matrix composition:** Frontend computes B × A; backend does the same for animation
- **Determinant guide:** White diagonal line visible in the scene (optional visual aid)

## Future Enhancements

- [ ] 3D matrix transformations (using `ThreeDScene`)
- [ ] Real-time parameter adjustment
- [ ] Export animations as GIF
- [ ] Eigenvalue/eigenvector visualization
- [ ] Comparison mode (side-by-side transformations)

## License

This project uses 3Blue1Brown's modified Manim fork (see `manim-master/` for details).

## Author

Created for linear algebra visualization and education.

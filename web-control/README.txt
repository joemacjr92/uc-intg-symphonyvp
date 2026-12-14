SymphonyVP Remote Visualization PoC — v4

This is a disposable read-only dashboard for the SymphonyVP /api/live SSE stream.
It runs on the intermediary machine and bridges the stream to the browser.

Files
- server.py       aiohttp web server and SSE bridge
- index.html      dashboard structure and curve-style selector
- styles.css      compact responsive layout
- app.js          live metrics and both curve renderers
- requirements.txt

Run
1. Install Python dependencies: pip install -r requirements.txt
2. Start: python server.py
3. Open: http://10.0.0.20:8091/

Configuration
The server defaults to SymphonyVP at http://10.0.0.56:19082 and listens on port 8091.
See server.py for environment overrides.

Curve views
- Symphony: preserves the PQ-coded horizontal axis, nit tick labels, and normalized LUT output.
- Tesseract: source nits to screen nits, both axes PQ-spaced, with "as mastered" line,
  brightest (frame_peak_nits), mapped for (source_peak_nits) and the point where the curve
  leaves 1:1 (first input differing by more than 5%).
- Both views use the same live lut_in_nits / lut_out data. The selector only changes presentation.

The dashboard intentionally does not render the histogram. The visible metric cards are
Frame Peak, Smoothed Peak, and Brightness. Display Peak remains an internal live scale
for the Tesseract vertical axis; Display Peak and Dark Scene Boost are not shown as cards.

This is a throw-away PoC. No SymphonyVP or Unfolded Circle integration code is changed.

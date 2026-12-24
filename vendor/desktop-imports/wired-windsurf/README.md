# 2D to 3D Wireframe Creator

A modern web application for creating 3D wireframes from 2D drawings. Built with HTML5 Canvas, Three.js, and Tailwind CSS.

## Features

- **2D Drawing Tools**
  - Line tool for drawing straight lines
  - Rectangle tool for creating boxes
  - Circle tool for creating cylinders
  - Polygon tool for custom shapes (double-click to complete)

- **3D Wireframe Generation**
  - Extrude 2D shapes into 3D wireframes
  - Adjustable extrusion depth
  - Customizable wireframe color
  - Adjustable line width

- **3D View Controls**
  - Left-click drag to rotate
  - Right-click drag to pan
  - Scroll to zoom
  - Auto-rotate toggle
  - Reset camera button

- **Export**
  - Export wireframe data as JSON

## How to Use

1. **Draw in 2D Canvas**
   - Select a tool from the toolbar (Line, Rectangle, Circle, or Polygon)
   - Click and drag on the 2D canvas to draw shapes
   - For polygons: click to add points, double-click to complete the shape
   - Use the Clear button to reset the canvas

2. **Adjust Settings**
   - Use the Extrusion Depth slider to set how deep the 3D extrusion should be
   - Change the wireframe color using the color picker
   - Adjust line width with the slider

3. **Convert to 3D**
   - Click "Convert to 3D Wireframe" to generate the 3D wireframe
   - The 3D view will update automatically

4. **Navigate 3D View**
   - Left-click and drag to rotate the wireframe
   - Right-click and drag to pan the view
   - Scroll to zoom in/out
   - Toggle auto-rotation for continuous spinning
   - Reset camera to return to default view

5. **Export**
   - Click "Export JSON" to download your wireframe data

## Technology Stack

- **HTML5 Canvas** - 2D drawing
- **Three.js** - 3D rendering
- **Tailwind CSS** - Styling
- **Vanilla JavaScript** - Application logic

## Running the Application

Simply open `index.html` in a modern web browser. No build process or server required.

## Browser Compatibility

Works best in modern browsers:
- Chrome/Edge (recommended)
- Firefox
- Safari

## Tips

- Draw multiple shapes before converting to create complex wireframes
- Use the polygon tool for custom shapes
- Adjust the extrusion depth to create different 3D effects
- Use auto-rotate to showcase your wireframe from all angles

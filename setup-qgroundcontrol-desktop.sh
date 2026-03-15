#!/bin/bash
# QGroundControl Desktop Setup Script
# This script installs QGroundControl as a desktop application

echo "=========================================="
echo "QGroundControl Desktop Setup"
echo "=========================================="

# Check if QGroundControl.AppImage exists in current directory
if [ ! -f "QGroundControl.AppImage" ]; then
    echo "ERROR: QGroundControl.AppImage not found in current directory!"
    echo "Please download it first from: http://qgroundcontrol.com/"
    echo "Or run: wget https://d176tv9ibo4jno.cloudfront.net/latest/QGroundControl.AppImage"
    exit 1
fi

echo "Step 1: Creating installation directory..."
sudo mkdir -p /opt/qgroundcontrol

echo "Step 2: Moving QGroundControl to /opt/qgroundcontrol/..."
sudo cp QGroundControl.AppImage /opt/qgroundcontrol/
sudo chmod +x /opt/qgroundcontrol/QGroundControl.AppImage

echo "Step 3: Downloading QGroundControl icon..."
sudo wget -q https://raw.githubusercontent.com/mavlink/qgroundcontrol/master/resources/icons/qgroundcontrol.png -O /opt/qgroundcontrol/qgroundcontrol.png 2>/dev/null

# If icon download fails, create a simple placeholder
if [ ! -f "/opt/qgroundcontrol/qgroundcontrol.png" ]; then
    echo "Icon download failed, using system default icon..."
    ICON_LINE="Icon=applications-other"
else
    ICON_LINE="Icon=/opt/qgroundcontrol/qgroundcontrol.png"
fi

echo "Step 4: Creating desktop entry..."
sudo tee /usr/share/applications/qgroundcontrol.desktop > /dev/null <<EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=QGroundControl
Comment=Ground Control Station for Drones
Exec=/opt/qgroundcontrol/QGroundControl.AppImage
${ICON_LINE}
Terminal=false
Categories=Utility;Development;
StartupNotify=true
StartupWMClass=QGroundControl
EOF

echo "Step 5: Setting permissions..."
sudo chmod +x /usr/share/applications/qgroundcontrol.desktop

echo "Step 6: Updating desktop database..."
sudo update-desktop-database /usr/share/applications/ 2>/dev/null

echo ""
echo "=========================================="
echo "Installation Complete!"
echo "=========================================="
echo ""
echo "QGroundControl is now installed as a desktop application."
echo ""
echo "To launch it:"
echo "  1. Search for 'QGroundControl' in your application menu"
echo "  2. Or run from terminal: /opt/qgroundcontrol/QGroundControl.AppImage"
echo "  3. Or run in background: /opt/qgroundcontrol/QGroundControl.AppImage &"
echo ""
echo "You can now pin it to your taskbar/favorites!"
echo ""

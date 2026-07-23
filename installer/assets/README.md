# Icon Placeholder

This directory should contain `app_icon.ico` for the Windows application icon.

To generate an icon:
1. Create or obtain a 256x256 PNG icon
2. Convert to .ico format using:
   - Online: https://convertico.com/
   - PowerShell: Use System.Drawing to create multi-size ICO
   - Python: `pip install Pillow` then `PIL.Image.save('app_icon.ico', format='ICO', sizes=[16,32,48,64,128,256])`

The icon is referenced in:
- `windows_control_center.spec` (PyInstaller builds)
- `installer/wcc_setup.iss` (Inno Setup installer)

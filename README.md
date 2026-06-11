# Mouse Battery Checker

一个只在运行时读取 Logitech G Pro X Superlight 电量的小工具。

## 使用

双击 `check_mouse_battery.bat`。

程序不会常驻后台，不会自启动，也不会修改鼠标配置。

## 调试

如果没有读到电量，运行：

```bat
python mouse_battery.py --debug
```

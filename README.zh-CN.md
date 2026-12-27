# 台灯自然节律

[English](README.md)

一个根据人体与照度事件调节台灯亮度的 Home Assistant 自动化蓝图。灵感来自小米台灯的使用场景，通过太阳高度与平滑的时间曲线计算目标亮度。仅在台灯已开启时调节亮度，保留现有色温与颜色。

## 安装蓝图

1. 把 `blueprints/automation/desk_lamp_rhythm.yaml` 复制到 Home Assistant 配置目录下的 `blueprints/automation/ha-desk-lamp-rhythm/`。
2. 重新加载自动化。在 **设置 > 自动化与场景 > 蓝图** 中，从 **Desk lamp rhythm** 创建自动化。
3. 选择台灯以及三个“有人且满足照度条件”的二进制传感器。三个条件分别为低于 50 lux、低于 200 lux、高于 500 lux。传感器必须产生 `off` 到 `on` 的状态变化。
4. 创建并选择一个专用计时器辅助实体。检测到手动调光后，自动化会启动 30 分钟倒计时。
5. 选择亮度控制总开关和睡眠模式开关。可使用 switch 或 input_boolean。开启总开关，关闭睡眠模式。
6. 手动打开台灯，并将亮度调到高于 5%。触发一个传感器，在自动化追踪中检查执行结果。

蓝图使用当前的 `triggers`、`actions` YAML 语法。请使用较新的 Home Assistant 版本。本项目尚未确定最低版本，也未完成 Home Assistant 完整配置架构验证。

## 了解调节规则

| 事件 | 亮度范围 |
| --- | --- |
| 低于 50 lux 有人 | 30–80% |
| 低于 200 lux 有人 | 20–55% |
| 高于 500 lux 有人 | 8–15% |

太阳高度用于平滑混合白天目标与中间目标。另一条时间曲线再将结果与夜间最低值混合。无法读取太阳高度时，改用时间估算日照。这些数值是舒适度预设，不是医疗建议。

事件发生后等待两秒再计算目标。低于 50 lux 的传感器在四秒内有状态变化时，深暗档优先于低于 200 lux 的档位。200–500 lux 区间保持原有亮度。目标仅在传感器事件发生时重新计算，没有定时刷新，计时器结束也不会自行恢复调节。

目标与当前亮度至少相差四个百分点才开始调节。调节分五步，每步间隔一秒。每步都检查计时器、台灯开关、总开关、睡眠模式以及当前亮度。台灯关闭时不会自动开灯，亮度不高于 13/255 时也不会调整。

手动调光检测依赖 Home Assistant 的 context。灯在两次状态中均为 `on`，且新亮度事件没有父 context 时，启动手动保持计时器。不同集成的 context 行为可能不同。请确认自动化产生的亮度事件带有父 context，否则渐变本身可能触发保持。每盏灯使用独立计时器，避免其他控制器同时写入亮度。

## 离线检查文件

在项目目录执行以下命令。

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python tests.py
```

检查会解析蓝图输入和 Jinja 模板，计算 12,960 个目标值，验证档位重叠优先级，并检查渐变保护条件。测试只使用模拟数据，不会连接 Home Assistant 或真实台灯。

目标计算来自已在 Home Assistant 中验证的配置。本次导出的蓝图仅完成离线检查，尚未进行真实设备上的导入与运行测试。请按自己的集成确认亮度支持、传感器含义和 context 行为。本项目不包含遥测、凭据或设备标识。

如果这个项目对你有帮助，欢迎给项目点个 Star，也欢迎关注 [X 上的 @appleandtesla](https://x.com/appleandtesla)，一起交流。

[X · @appleandtesla](https://x.com/appleandtesla) · [Website](https://www.rikustar.com/)

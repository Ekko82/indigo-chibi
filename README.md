# Indigo · 蓝发长外套 Q 版角色

Indigo 是一个带骨架的三维角色。用 Blender 可以编辑发束、衣服、描边和姿势。只想看模型时，下载离线预览，双击打开就能旋转和缩放。

[下载完整模型包](https://github.com/Ekko82/indigo-chibi/releases/download/v1.0.0/Indigo.zip) · [单独下载离线预览](https://github.com/Ekko82/indigo-chibi/releases/download/v1.0.0/Indigo.html) · [360° 转台视频](https://github.com/Ekko82/indigo-chibi/releases/download/v1.0.0/Indigo-360.mp4) · [查看八个角度](previews/fixed_angles.png)

![Indigo 的正面、垂手侧面和背面渲染图](previews/turnaround.png)

## 选哪个文件

| 文件 | 用途 |
| --- | --- |
| [Indigo.blend](Indigo.blend) | Blender 4.5 工程。贴图已打包，时间轴上有七个静态视图。 |
| [Indigo.glb](Indigo.glb) | 通用三维模型。默认双臂略微向外，保留骨架、形态键和内嵌贴图。 |
| [Indigo.vrm](Indigo.vrm) | VRM 1.0 人形模型。默认 T 姿势，映射了 22 个人形骨骼。 |
| [Indigo-Standing.vrma](Indigo-Standing.vrma) | 在支持 VRM Animation 的应用中导入这个姿势，恢复上图的正面站姿。 |
| [Indigo.html](Indigo.html) | 单文件离线预览。支持自动旋转、分区放大、三视图和滑动对照。 |

下载包还包含 [11 张透明底渲染图](previews/)、[脸部贴图](textures/neutral.png) 和 [使用说明](使用说明.txt)。角色使用静态面部贴图，没有绑定眨眼、口型或其他表情。

“自由查看”和转台视频保持同一站姿。“对照查看”会切换为图中的三种姿势，侧面放下手臂，背面单独调整脚距和衣摆。左侧默认显示 Blender 渲染图，也可以选择自己的参考图。参考图只在浏览器本地读取，关闭页面后清除。

## 从脚本重建

已用 Blender 4.5.14 LTS 和 Python 3.13 验证。下面的命令在仓库根目录运行，假设 `blender` 在 PATH 中。请先保存自己的修改，导出会覆盖同名文件。

仓库已经带有贴图。修改 [paint.py](scripts/paint.py) 后，才需要先用系统 Python 重新绘制脸部。

```sh
python -m pip install -r requirements.txt
python scripts/paint.py
```

只生成 Blender 工程和 GLB，跳过渲染。

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/build.py -- --export --views=
```

要更新全部透明底渲染图和离线查看器，请用下面的命令。最后一步使用系统 Python 和 Pillow。

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/build.py -- --export --scale 8 --views front,side,back,three_quarter,near_side,reverse,opposite,rear_angle,still_side,still_back,left_rear
blender -b --factory-startup --python-exit-code 1 -P scripts/pack_mesh.py
python scripts/viewer.py
```

### VRM 和站姿

导出需要 [VRM Add-on for Blender 4.10.2](https://github.com/saturday06/VRM-Addon-for-Blender/releases/tag/v4.10.2)。将插件压缩包的内容解压到 `tools/vrm_addon/`，确保这个目录下直接有 `__init__.py`。脚本只在当前 Blender 后台进程中启用插件。

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/export_avatar.py
blender -b --factory-startup --python-exit-code 1 -P scripts/standing.py -- export
```

要检查文件能否重新导入，用 `scripts/check_import.py -- blend`、`-- glb` 或 `-- vrm`。站姿检查会给刚导入的 VRM 加载 VRMA。结果写入 `checks/roundtrip/`。

```sh
blender -b --factory-startup --python-exit-code 1 -P scripts/check_import.py -- vrm
blender -b --factory-startup --python-exit-code 1 -P scripts/standing.py -- check
```

### 预览图和打包

`showcase.py` 和 `movie.py` 的排版使用 Windows 系统字体。其他系统可更换脚本中的字体路径。编码视频还需要 PATH 中的 FFmpeg 支持 libx264。仅打包已有成品时，运行最后一行即可。

```sh
python scripts/showcase.py
blender -b --factory-startup --python-exit-code 1 -P scripts/orbit.py -- 192 1080
python scripts/movie.py
python scripts/package.py
```

## 许可

本仓库的模型、贴图、渲染图、预览器、文档及代码采用 [MITNC-1.0（MIT + NO CLAUDE）](LICENSE)，属于源码可用许可（source-available）。第 2 节排除了 Anthropic 及条款列明的关联方和系统。其他符合条件的使用者可以修改、商用和再分发，须保留版权声明、许可文本及第 2 节的限制。

VRM 文件保留 [VRM 1.0 的标准许可字段](https://github.com/vrm-c/vrm-specification/blob/master/specification/VRMC_vrm-1.0/meta.md)，`otherLicenseUrl` 指向本项目的 MITNC-1.0 条款。第三方工具和依赖各自沿用原许可。

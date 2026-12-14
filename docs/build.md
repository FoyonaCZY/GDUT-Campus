# 本地构建与发布

从仓库根目录运行命令。建议在空间充足的磁盘使用短路径，例如 `D:\Projects\GDUT-Campus`。脚本将模型、打包文件和虚幻派生数据写入工作区。首次构建会下载贴图，虚幻首次编译着色器可能需要较长时间。

## 环境

使用 Python 3.11 虚拟环境和 Node.js 24。Windows 使用本机中文字体。Ubuntu 安装 `fonts-noto-cjk`。也可把 `GDUT_FONT` 指向中文字体文件，集合索引由 `GDUT_FONT_INDEX` 指定。不同字体、几何库和图片编码器可能产生不同的字形和文件哈希。

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
npm ci --ignore-scripts
npm run build
npm test
npm run serve
```

浏览器测试默认使用本机 Chrome，也可以指定 `CHROME_BIN`。桌面高清模式静止后进行 16 次采样，触屏设备默认进行 4 次采样。详见[加载与画质](web.md)。没有独立显卡的环境可以运行 `npm test -- --software`，通过 SwiftShader 在 `#eco` 模式测试真实渲染、移动和光照切换。该模式取消实时阴影和静帧叠加，减少远处的植被实例，保留原始建筑与步行碰撞。运行 `npm run offline` 生成单文件离线版。建模脚本读入相对轮廓与路径，按程序生成外墙、标牌、道路、树木和设施。使用 `python tools/build.py blender` 可生成 Blender 文件，需另装匹配 Python 版本的 bpy 4.5。重新解析规划图时才需要 PyMuPDF 与放在 `reference/plan.pdf` 的公开公示图。

## Windows 轻量版

使用 [Godot 4.7](https://godotengine.org/download/windows/) 的 Forward+ 渲染器。生成贴图资源时需要正常的图形驱动。

```powershell
$env:GODOT_BIN = 'D:\Godot\Godot_v4.7.2-stable_win64_console.exe'
npm run game
& $env:GODOT_BIN --path game
```

使用 `tools/windows.ps1 -Target Godot -GodotTemplate <导出模板路径>` 可生成本地启动器和 PCK。分发前请随游戏提供 [Godot 许可与第三方声明](https://godotengine.org/license/)。

## 虚幻第一人称原型

如需复现已发布版本，请优先使用[同版开发包](developer-map.md)。以下流程用于从源码修改和生成模型。重建会按清单下载并验证 Poly Haven 的植被和表面资源。程序使用本机中文字体，不分发字体文件。跨系统生成的文字轮廓与纹理可能不同。开发包已固定这些轮廓和实例位置。

本机测试环境为 UE 5.9，安装核心和 Templates and Feature Packs。脚本会从本机标准第一人称模板复制移动、鼠标和角色资源。生成的 Content 目录保留在本地。编辑过关卡后请在另一个干净目录生成更新版本，以便对比合并。

```powershell
$ue = 'D:\Epic Games\UE_5.9'
npm run unreal
.\Unreal\OpenCampus.ps1 -EngineRoot $ue -ImportOnly
.\Unreal\VerifyWalking.ps1 -EngineRoot $ue -ApplyLighting -Render
.\Unreal\BuildWalking.ps1 -EngineRoot $ue
.\tools\windows.ps1 -Target Unreal
```

`OpenCampus.ps1` 会从模板生成本机 DefaultEngine.ini，创建晴天、傍晚和夜景三个关卡并设置游戏模式。首次生成后运行一次带 `-ApplyLighting` 的验证脚本，保存光照和渲染所需的材质标记。只做检查时省略该参数。`-Render` 会在 `views/UE5` 生成场景截图、固定对照机位和 33 个起点的三种光照预览。需要复用已有的 D 盘缓存时，可在运行脚本前把 `GDUT_UE_CACHE` 指向指定目录。项目编辑、烘焙和 Windows 打包由本机完成。GitHub CI 核对虚幻导入所需的网格、坐标、边界和挂接关系。

双击生成的虚幻漫游启动器可切换光照、画质和起点。WASD 步行，左 Shift 快跑，鼠标转向，Alt + F4 退出。启动器中按 G 或点击分辨率进入画面设置。可直接执行 `Unreal/Build/Windows/GDUTWalk.exe` 从默认起点进入。

### 导出开发包

`model/GDUT.glb` 是共享层，`model/GDUT-UE.glb` 保留高精度实体几何和整校布置。虚幻导入时的局部原点网格库与实例变换分别在 `Library.glb` 和 `placements.json` 中。检查时会对比每个三角面的顶点属性和坐标转换，灯光与碰撞还需在引擎内验证。不要把虚幻自动生成的 Content、Saved、Intermediate 或构建缓存直接加入普通 Git 历史。

完成对应提交的原生模型生成与核对后，运行 `python tools/map_release.py --tag v0.6.0`，把版本号换成实际发布的标签。工具按文件清单生成开发包、独立 GLB 和散列记录到 `.work/developer-kit`。解压到新目录并运行包内校验工具后，把三件附件放入同一 GitHub Release。网页 `main` 的自动部署不上传这些文件。摄影档默认使用 125% 的内部渲染比例，画面设置中可以手动调整为 58% 到 150%。输出分辨率与内部比例分开选择。

### 虚幻版性能复测

[按起点复测漫游](developer-map.md#测量漫游性能)使用打包后的 Windows Development 客户端。极致档默认以输出分辨率的 100% 渲染，保留 Lumen、虚拟阴影贴图、TSR、原有 Nanite 精度和可视距离。启动器按档位调整间接光探针、粗糙表面的反射、雾和软阴影的采样。云影限定贴图大小和每条射线的采样次数，保留引擎默认的时序设置。摄影档保留较高的独立预算。

比较前后版本时，使用相同的场景、时段、输出尺寸和内部比例。把正常漫游和固定步进的结果分开记录。测试数据和日志保存在本机 `.work` 目录。

以下数据采集于[渲染调校版本](https://github.com/FoyonaCZY/GDUT-Campus/commit/dd82c4f7c12b31665520e945bfbc554c05e0ef01)，时间早于西三楼梯和街景更新。在一台 RTX 5060 Ti 8 GB 上，用同一份 UE 5.9 Development 客户端比较调校前后的极致档。旧参数复现早期测试，TSR 历史缓冲为 175%，反射降采样系数为 1，其他未指定的灯光和阴影采样使用引擎的 Epic 默认值。两边均使用 2560×1440 输出、100% 内部渲染，不使用帧生成。每条路线用 `--matched` 采集 600 帧，剔除 120 帧预热，校验人物两次采样位置。下表是单次离屏测试，不代表最低帧率或显示器实际呈现的帧率。

| 起点 | 时段 | 调校前 fps | 调校后 fps | 新版帧时间 P95（毫秒） |
| --- | --- | ---: | ---: | ---: |
| 12 生活西区 | 晴天 | 39.05 | 64.42 | 16.87 |
| 02 图书馆 | 晴天 | 39.76 | 66.45 | 16.25 |
| 01 南门 | 晴天 | 44.57 | 72.81 | 14.87 |
| 14 西三食堂 | 傍晚 | 36.52 | 64.04 | 16.73 |
| 22 下沉商街 | 夜间 | 36.20 | 61.25 | 17.64 |
| 17 西三宿舍 | 夜间 | 35.57 | 59.65 | 18.00 |

六条路线各 480 个样本，按总帧数除以总耗时得到 38.4 和 64.5 fps。平均 GPU 耗时从 25.6 毫秒降至 14.9 毫秒。部分西区机位启动时仍出现一次非 Nanite 网格虚拟阴影页队列的警告，冷启动和运行中卡顿需分开测量。

## 发布

[Campus 流水线](../.github/workflows/campus.yml) 在拉取请求和推送到 main 时测试。生产任务只接受本仓库 main 上通过校验的构建。它取得测试时打包的同一份归档，校验摘要，使用独立 SSH 账号交给[站点接收程序](../deploy/receive.py)。服务器检查文件路径、类型、哈希和模型分块完整性，再以软链接原子切换。源站验证失败自动切回旧目录，公网随后独立核对全部文件。

[部署配置与回滚](../deploy/README.md)包含新站点初始化、密钥边界及恢复入口。

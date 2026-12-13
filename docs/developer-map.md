# 大学城漫游开发包

同一版地图提供两种用法。需要查看或二次建模时，可在 [Releases](https://github.com/FoyonaCZY/GDUT-Campus/releases) 下载 `GDUT-UE.glb`。在 Blender 等软件里按场景导入，保留网格实例。它使用米制、Y 向上的 glTF 坐标，包含全校布置、近景几何和材质。部分灯光效果由虚幻生成。

要继续开发虚幻项目，请下载同一个 Release 下的 `GDUT-Campus-UE5.9.zip`。包内已经有对应的模型库、纹理、每个实例的位置、材质绑定、碰撞与光照脚本。用这个压缩包就能生成关卡，无需再下载单独的 GLB，也不需要 Node.js、Blender、拍摄原片、点云或重新生成字形。

## 校验下载

把文件解压到新的可写目录。保留原有目录层级，在含有 `MAP.json` 的根目录打开 PowerShell。使用 Python 3.11 或更新版本运行下列命令。校验只读取文件，不下载数据。

```powershell
python .\tools\verify_map.py
```

如果同时下载了 GLB，并把它放在解压目录旁，可以一起核对。

```powershell
python .\tools\verify_map.py --scene ..\GDUT-UE.glb
```

`MAP.json` 中的 `revision` 是配套源码提交。校验器核对纹理清单、逐文件 SHA-256、模型库、三角面、实例和材质槽。另可用 `Get-FileHash -Algorithm SHA256` 对照 Release 里的 `SHA256SUMS.txt`。不同版本的 GLB 和导入包请分开存放。

## 生成可编辑的虚幻关卡

实测环境为 Windows、UE 5.9 和 DirectX 12。请在本机安装对应版本和 Templates and Feature Packs，首次导入用较快的本地磁盘，并留足构建缓存空间。使用 PowerShell 7，把下面的引擎路径换成自己的安装目录。

```powershell
$ue = 'D:\Epic Games\UE_5.9'
.\Unreal\OpenCampus.ps1 -EngineRoot $ue -ImportOnly
.\Unreal\VerifyWalking.ps1 -EngineRoot $ue -ApplyLighting
.\Unreal\OpenCampus.ps1 -EngineRoot $ue
```

导入过程会先保存网格库，结束第一个编辑器进程释放内存，再创建关卡。项目位于 `Unreal/GDUTWalk/GDUTWalk.uproject`。在内容浏览器中打开 `/Game/GDUT/Campus`、`CampusEvening` 或 `CampusNight`。点击播放可用 WASD 步行、鼠标环顾，按住左 Shift 加速。`Unreal/GDUTWalk/Saved/GDUT-validation.json` 保存各地图的起点、碰撞、材质和实例核对结果。

`SourceArt/Library.glb` 是局部坐标下的可复用模型库。整校位置在 `placements.json` 中，由导入器负责换轴和米到厘米的转换。请勿将模型库作为整校拖入原点。如需完整布好的场景，请使用 Release 单独提供的 GLB。

## 打包与后续修改

关闭编辑器后，可以按需执行下列命令。第一条会从真实关卡生成启动器预览，耗时较长。第二条构建开发版 Windows 客户端，第三条在工程根目录生成启动器。

```powershell
.\Unreal\VerifyWalking.ps1 -EngineRoot $ue -Render
.\Unreal\BuildWalking.ps1 -EngineRoot $ue
.\tools\windows.ps1 -Target Unreal
```

首次导入后可以直接编辑生成的资产。再次运行打开脚本会保留已有地图。升级时请解压到新的目录，先独立验证，再迁移自己的资产。源码仓库默认忽略生成的 `Content`、`.uasset` 和 `.umap`，手工制作的蓝图和关卡请另行版本管理或备份。

## 来源和边界

校园模型采用相对坐标，部分街段参考了实拍视频的多视角重建。未测量区域、植被、柜台商品与室内陈设有估计成分，不用于测绘、工程或导航。公开文件不含个人录制的原片、账号或本机缓存。

- [项目源码](https://github.com/FoyonaCZY/GDUT-Campus)与地图沿用项目现有权利声明。公开下载不自动授予其他版权许可。
- 校外背景采用 © OpenStreetMap contributors、Overture Maps 及 Q. Shi 等人的数据。详见 [数据说明](../data/NOTICE.md)和[背景数据库](https://github.com/FoyonaCZY/GDUT-Campus/blob/main/data/surroundings.json)。
- 植物、部分表面和天空采用 [Poly Haven 的 CC0 素材](https://polyhaven.com/license)。具体文件、上游地址和散列见 `source/native_assets.json` 与 `data/pbr/sources.json`。
- 引擎和模板由开发者从本机安装中取得，适用 [Unreal Engine 许可协议](https://www.unrealengine.com/eula/unreal)。本包不含引擎、模板二进制文件、系统字体文件或游戏安装程序。

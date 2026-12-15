# 大学城漫游开发包

### 还原 v0.8.1 的虚幻工程或整校 GLB

从 [Releases](https://github.com/FoyonaCZY/GDUT-Campus/releases) 取得 `GDUT-Campus-v0.8.1.zip`，解压到新的可写目录。保留里面的 `update.zip`。在同一目录中打开 PowerShell，使用 Python 3.11 或更新版本执行所需命令。工具只使用 Python 标准库。

| 用途 | 命令 | 输出 |
| --- | --- | --- |
| 虚幻开发、漫游和骑行 | `python restore_map.py kit --download` | `GDUT-Campus-UE5.9` |
| Blender 等 glTF 软件查看米制整校场景 | `python restore_map.py scene --download` | `GDUT-UE.glb` |

`--download` 从本仓库 v0.7.0 的发布页下载所需基础文件。它们的校验值固定在脚本中。已经有 v0.7.0 原始的 `GDUT-Campus-UE5.9.zip` 或 `GDUT-UE.glb` 时，把对应文件放在当前目录或通过 `--base` 指定其目录，去掉 `--download` 即可离线重建。此版本已合并此前的增量更新。

脚本读取基准文件中完全相同的网格段，合并新数据并核对每个结果的 SHA-256。已有目标文件或目录不会被覆盖。可用 `--output` 选择其他输出位置。开发包不需要另取整校 GLB，也不需要原始实拍或私人资料。

### 室外街景与南门

南门、步道和环湖树位来自共享模型。四座楼梯各有四段台阶和三处水平平台，基础踏步与步行检测共用相同几何。石凳与树穴冲突的位置取消石凳。南门的踏步数量、绿篱层次、灯具及栏杆转折按正面和侧面照片推定，细部尺寸未经实测。

虚幻版在 `tools/precinct/surface_runs.py` 中从导出网格提取人行道外边线。只有两侧采样符合实际路面类型的片段才布置路缘石、排水构件和绿化。草地的放置范围扣除了道路、水体、建筑和球场等区域，靠近通道的位置留出空隙。小型地被只在近处显示。树位复用旧版的原点，3,924 棵常绿树改用场景内已有的扫描素材。局部枝叶、街边摊车、井盖及景观灌木均属美术补建。静态 GLB 与低负载网页不加载这一层。

要从零生成建筑和室外层，在仓库根目录使用 `npm run unreal`。若只更新虚幻街景层，在已准备好原生资源的源码目录中先运行 `node tools/street_anchors.mjs` 和 `python tools/precinct/surface_runs.py`，再运行 `node tools/precinct/build.mjs`。开发包内含生成好的资源，可以直接导入，不需要重新计算种植掩膜或生成字体。

### 玩家身边的结构

虚幻版在 `SourceArt/Precinct.glb` 和 `precinct.json` 中保存地面细节与室内组装件。东一增加了弧形铺石、带排水沟的缘石、花池压顶与绿化、室外机、取餐台、独立窗贴和停车架。图书馆增加了门槛地垫、还书机、书脊、台灯和运书车。宿舍的接水台与空调管路、部分教学楼的立管和线槽下灯具共用构件。窗贴、室内标识和未拍到的设备按校园环境设计，不代表现实中的服务、营业时间或实际布置。网页版保留轻量结构。

更换文字时可在源码仓库用 `python tools/precinct/signs.py` 重新生成字形轮廓。街景层只使用原有材质槽，按实体面生成窗贴和字牌。

`CollisionRuns.py` 只对同一朝向、同一高度、等间距的连续窗墙和栏杆合并碰撞。可见实例仍保留原细节。它直接复用导入库内的三角面，不在两个单元间补面。74,946 个单元组合为 14,362 个碰撞体。合并仅允许原坐标取整范围内的误差，当前栏杆中心最大偏移约 0.60 毫米，窗墙约 0.007 毫米。打包前要检查三张地图的 `collision_runs`、`precinct` 与 `routes`。更改模块时还可在源码仓库运行 `python -m unittest discover -s tests -p test_static_runs.py`。

### 实体窗墙与建筑剖面

本版在 68 栋楼的规则立面上拆除 3,759 条整面窗带，按原有开间重做 35,250 组窗墙。教学及办公类占 5,452 组，实验类占 10,812 组，宿舍占 18,986 组。这个数字按网格开间统计，多栋楼会复用构件。偏斜、错层、残跨和不规则墙面保留原有处理。

- 37 号[图书馆侧梯](https://gdut.czy.ee/#view=图书馆侧梯&walk)正对南侧梯段。两侧梯的位置根据正面和斜向照片重新估计。主梯下方可横穿，转角两面挑空，入口分前后两道玻璃门。
- 38 号[东一弧廊](https://gdut.czy.ee/#view=东一弧廊&walk)对着两段短梯。从弧廊侧面看，一二层玻璃分别退到不同半径，后面有弧形餐位。外挑板的径向梁和护栏沿曲线生成。
- 39 号[教三走廊](https://gdut.czy.ee/#view=教三走廊&walk)与 40 号[东一栋外廊](https://gdut.czy.ee/#view=东一栋外廊&walk)可看窗洞、开启扇和窗后陈设。模型在普通宿舍窗后预留约 1.68 米，教室和实验室约 2.26 米，转角缩到约 0.48 米。只搭了从窗外能看到的部分，不支持进入这些房间。内部布置、构件尺寸、门扇状态均含设计推定。

在开发包根目录执行 `npm ci` 和 `npm run sections`，用支持 WebGL 2 的浏览器打开 `views/建筑剖面.html`。查看器离线使用，从 `SourceArt/Library.glb`、`Precinct.glb` 及其定位文件提取六组构件，按米显示。可旋转、缩放、关掉玻璃、看线框和拖动剖切面。橙线是切面与实物网格的交线。图书馆外廊和东一南翼按构件组展示，其他分组的主体、绿化和招牌不会一并出现。

在仓库中，`source/native_bays.py` 按每层原墙的方向和长度布置三层相互对齐的实例。22 层负责墙体、窗洞和碰撞，23 层包含窗框、五金与室内构件，24 层是独立玻璃。修改 `source/bay_joinery.py` 或 `source/bay_rooms.py` 后要重新生成虚幻和网页数据。几何回归见 `tests/test_structure.py` 和 `tests/window_bays.test.mjs`。

### 建筑与通行

开发包按 v0.8.1 的平面和碰撞重新导入。请在新目录首次运行 `Unreal/OpenCampus.ps1`。如果沿用旧地图，只替换近景库会保留旧入口和隔墙。完整的建筑生成代码在同名 Git 标签中。

- 从 32 号起点正对东二②号门，穿过三层门框进入公共餐厅。中央通道延伸到取餐台前，后排有横向过道。35 号起点可直接进入餐厅。平面参考建筑轮廓和门口照片，厅内进深、16 组四人桌和三个档口的布置为美术设计。
- 西四 33 号起点正对转角饮品店。玻璃门、侧招、杯架、灯片和顶棚独立建模。灯片里的九种商品共用一张合成贴图，店内菜单和实物供应可能不同。
- 东区商业中心以图纸中东区服务中心的南立面为定位参考，保留两边退台、中间突出的门廊和后场轮廓。迎面从右手梯段上楼，转向左侧返回外廊。商业中心所在楼栋、楼梯转向、后场分隔和尺寸有待实测。虚幻版起点 34、36 分别位于楼前和二楼外廊。网页版可搜索“东区商业中心”进入。
- 东西区宿舍的外廊底板沿各自的平面轮廓闭合。西三的中庭和楼梯开口保留。窗侧百叶、晾晒物、空调和水台按不同的开间组合布置，宿舍内没有建可走入的房间。

东二外梯从②号门旁出发，面向建筑时沿右侧弧墙上行。踏步、平台、侧墙、扶手、上层楼板开口和走路碰撞都基于 `source/east_flight.json` 中的同一圆心和沿弧距离。修改参数后须同时运行网页和虚幻构建。走测起点为 31 号，`eastPlan` 和 `eastBend` 为俯视复核机位。楼梯的实际走向来自现场反馈，32 级踏步与曲率为估计值。

东二外梯的梯下通道、两处休息平台、②号门前场和西四转角、咖啡店、临街平台由共享模型生成。外梯以当前平面定位为基础，开间、弧面半径、室内纵深和门窗开启状态是根据照片推定的近似值。餐厅深处和厨房没有完整建模。近景另有宿舍及教室开启扇、窗台型材、立面遮阳片和排水管接头。

## 虚幻近景

含有 `SourceArt/Closeup.glb` 的版本会在首次导入后生成街景层，三张地图使用相同的安装点。旧车、长椅和垃圾箱保留原有碰撞，近景网格用 Nanite 和实例化渲染。灯座、散落的树叶、路边排水箅子以及西四柜台的小件是根据现有地图补的环境细节，位置和外观未经逐件测量。整校静态 GLB 只含基础场景，近景库和骑行动作随虚幻开发包分发。

`tools/exterior.cjs` 从建筑水平表面的边界、立柱圆环和已有外机网面生成屋面压顶、板沿滴水截面、柱顶收口和弧形风扇罩。过滤内部三角边、过窄面和不闭合的截面。虚幻使用 Nanite 和分组实例。网页版在近处加载精简轮廓，低负载模式跳过这一层。统计按来源网格计数，100 个网格中也包括连廊和场馆。这部分为美术推定，未逐项测绘。

窗框和窗台的安装点由 `tools/street_anchors.mjs` 根据原网格、朝向和窗户纹理的分格生成。已有近景五金的窗户跳过重复安装。新增型材以同一截面沿窗边生成，保留扣盖槽、压条和滴水边。`tools/gallery.cjs` 从玻璃和栏杆的纹理坐标读取开间，排除裁切残段和西三楼梯口。`source/gallery_profiles.js` 在相同的定位点放置窗洞收边、褶帘、成排百叶、管线桥架与晾衣杆。网页对不同部件分别限制可见距离和实例数量。低负载模式只保留基础建筑。

未拆分的窗带和网页远处的基础墙继续使用 `source/window_depth.hlsl` 估计室内纵深。已开洞的墙面直接显示窗后的网格。

餐厅近景库会按原地图坐标放置西四转角及二楼瑞幸、西四门厅、东二②号门和楼梯侧板。店内陈设和转角店招为参考设计，未还原全部室内空间。实拍照片只保留在本机。

已导入的工程可在备份后用 `./Unreal/Closeup.ps1 -EngineRoot $ue` 重新铺设近景，再运行 VerifyWalking。该脚本会保存三张生成的地图，保留原来的行走碰撞。重新制作资源时，在根目录运行 `npm ci`、`node tools/bake_cycles.mjs`、`node tools/closeup.mjs`、`node tools/street_anchors.mjs`、`python tools/precinct/surface_runs.py` 和 `node tools/precinct/build.mjs`。定位脚本根据 Library.glb 对路面高度重新采样。

## 校验下载

工程还原完成后，进入含有 `MAP.json` 的根目录打开 PowerShell。使用 Python 3.11 或更新版本运行下列命令。校验只读取文件，不下载数据。

```powershell
python .\tools\verify_map.py
```

如果同时下载了 GLB，并把它放在解压目录旁，可以一起核对。

```powershell
python .\tools\verify_map.py --scene ..\GDUT-UE.glb
```

`MAP.json` 中的 `revision` 是配套源码提交。校验器核对纹理清单、逐文件 SHA-256、模型库、三角面、实例和材质槽。另可用 `Get-FileHash -Algorithm SHA256` 对照 Release 里的 `SHA256SUMS.txt`。不同版本的 GLB 和导入包请分开存放。

## 生成可编辑的虚幻关卡

实测环境为 Windows、UE 5.9 和 DirectX 12。请在本机安装对应版本和 Templates and Feature Packs，以及 VS 2022 C++ 工具链（实测 MSVC 14.44、Windows SDK 10.0.26100、.NET Framework SDK）。从 Git 构建请先按仓库说明生成地图并运行 `npm run unreal`。本版开发包已经带有骑行数据，首次导入用较快的本地磁盘，并留足构建缓存空间。使用 PowerShell 7，把下面的引擎路径换成自己的安装目录。

```powershell
$ue = 'D:\Epic Games\UE_5.9'
.\Unreal\OpenCampus.ps1 -EngineRoot $ue -ImportOnly
.\Unreal\VerifyWalking.ps1 -EngineRoot $ue -ApplyLighting
.\Unreal\OpenCampus.ps1 -EngineRoot $ue
```

导入过程会先保存网格库，结束第一个编辑器进程释放内存，再创建关卡。项目位于 `Unreal/GDUTWalk/GDUTWalk.uproject`。在内容浏览器中打开 `/Game/GDUT/Campus`、`CampusEvening` 或 `CampusNight`。点击播放可用 WASD 步行、鼠标环顾，按住左 Shift 加速。V 切换视角，F 取还车，B 换车型，骑行时 A/D 转向，S 刹车。修改 `source/cycles.js` 后可用 `npm ci` 和 `node tools/bake_cycles.mjs` 重新生成骑行数据。`Unreal/GDUTWalk/Saved/GDUT-validation.json` 保存各地图的起点、碰撞、材质和实例核对结果。

`SourceArt/Library.glb` 是局部坐标下的可复用模型库。整校位置在 `placements.json` 中，由导入器负责换轴和米到厘米的转换。请勿将模型库作为整校拖入原点。如需完整布好的场景，请使用 Release 单独提供的 GLB。

## 打包与后续修改

关闭编辑器后，可以按需执行下列命令。第一条会从真实关卡生成启动器预览，耗时较长。第二条构建开发版 Windows 客户端，第三条在工程根目录生成启动器。

```powershell
.\Unreal\VerifyWalking.ps1 -EngineRoot $ue -Render
.\Unreal\BuildWalking.ps1 -EngineRoot $ue
.\tools\windows.ps1 -Target Unreal
```

首次导入后可以直接编辑生成的资产。再次运行打开脚本会保留已有地图。升级时请解压到新的目录，先独立验证，再迁移自己的资产。源码仓库默认忽略生成的 `Content`、`.uasset` 和 `.umap`，手工制作的蓝图和关卡请另行版本管理或备份。

## 测量漫游性能

构建上述客户端和启动器后，在工程根目录关闭编辑器和游戏，运行以下命令。默认从生活西区向前步行，第三条在夜间固定机位测试。

```powershell
python tools/bench_walk.py
python tools/bench_walk.py --spot 2 --preset 3 --frames 1200 --warmup 240 --matched
python tools/bench_walk.py --spot 17 --phase Night --stationary
```

脚本读取当前启动器的五档设置（0 流畅、1 均衡、2 高清、3 极致、4 摄影），使用主屏幕分辨率和所选档位的默认渲染比例。会单独创建测试目录，不更改玩家的显示设置。默认采集 600 帧，剔除前 120 帧，按剩余总耗时计算平均帧率。结果在 `.work/ue-bench-*/timings.json`，含实际输出尺寸、渲染比例、GPU 型号、驱动、角色两次采样的坐标（厘米）、帧时间分位数及耗时最高的渲染步骤。部分 GPU 计时有重叠，不能直接求和。

使用开发版客户端离屏渲染，不限帧，关闭垂直同步和音频。正常漫游时，帧率不同会改变同样帧数内的步行距离。比较移动路径时可加 `--matched`，让每帧游戏时间推进 1/60 秒，帧率仍按实际耗时计算。固定机位使用 `--stationary`。移动测试还应核对两份结果的 `positions_cm`，防止走入障碍物后仍把原地渲染算作漫游。比较前先跑一轮预热，并核对机位、时段、分辨率和 `r.ScreenPercentage`。离屏数据不包含真实窗口呈现和显示器延迟。完整 CSV 和日志会记录本机路径，仅保留在本地。

## 来源和边界

校园模型采用相对坐标，部分街段参考了实拍视频的多视角重建。未测量区域、植被、柜台商品与室内陈设有估计成分，不用于测绘、工程或导航。公开文件不含个人录制的原片、账号或本机缓存。

- [项目源码](https://github.com/FoyonaCZY/GDUT-Campus)与地图沿用项目现有权利声明。公开下载不自动授予其他版权许可。
- 校外背景采用 © OpenStreetMap contributors、Overture Maps 及 Q. Shi 等人的数据。详见 [数据说明](../data/NOTICE.md)和[背景数据库](https://github.com/FoyonaCZY/GDUT-Campus/blob/main/data/surroundings.json)。
- 植物、部分表面和天空采用 [Poly Haven 的 CC0 素材](https://polyhaven.com/license)。具体文件、上游地址和散列见 `source/native_assets.json` 与 `data/pbr/sources.json`。
- 引擎和模板由开发者从本机安装中取得，适用 [Unreal Engine 许可协议](https://www.unrealengine.com/eula/unreal)。本包不含引擎、模板二进制文件、系统字体文件或游戏安装程序。

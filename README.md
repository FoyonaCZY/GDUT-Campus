# 广工大学城 · 校园漫游

[进入校园](https://gdut.czy.ee/)　[低负载模式](https://gdut.czy.ee/#eco)　[社区讨论](https://github.com/FoyonaCZY/GDUT-Campus/discussions)　[地图纠错](https://github.com/FoyonaCZY/GDUT-Campus/issues/new/choose)　[路线图](docs/roadmap.md)　[场景校对](docs/visuals.md)　[构建和部署](docs/build.md)

**[下载完整高精度地图和虚幻开发包](https://github.com/FoyonaCZY/GDUT-Campus/releases/latest)**　[导入与校验说明](docs/developer-map.md)

- [南门](https://gdut.czy.ee/#view=南门&walk)的四座楼梯有独立的休息平台，步道与环湖石凳也已更新。虚幻版为室外场景单独制作了分段路缘、树池、排水槽、广场铺石和水边植物，常绿树沿用原树位并换用扫描树种。
- 想先转动模型看结构，可以从发布页单独下载文件名以 `-sections.html` 结尾的查看器，保存后在桌面浏览器里打开。图书馆服务台、东一餐区和宿舍外廊的完整近景随虚幻开发包提供，网页版及静态整校 GLB 有简化。
- 从近期版本下载增量包并解压。在新目录用 Python 3.11 以上运行 `python restore_map.py kit --download` 生成完整 UE 5.9 工程，或 `python restore_map.py scene --download` 生成整校 GLB。已有 v0.7.0 基础文件可离线复用，见[导入与校验说明](docs/developer-map.md)。
- 从[图书馆侧梯](https://gdut.czy.ee/#view=图书馆侧梯&walk)和[东一弧廊](https://gdut.czy.ee/#view=东一弧廊&walk)看台阶高差、挑空与弧形幕墙。[教三走廊](https://gdut.czy.ee/#view=教三走廊&walk)和[东一栋外廊](https://gdut.czy.ee/#view=东一栋外廊&walk)可以近看窗洞和室内陈设。开发包提供[可旋转的建筑剖面](docs/developer-map.md#实体窗墙与建筑剖面)。
- 东二外梯、东二②号门和西四店门可从虚幻启动器的近景页直达。网页可从[东二食堂](https://gdut.czy.ee/#view=东二食堂&walk)和[西四食堂](https://gdut.czy.ee/#view=西四食堂&walk)进入。
- 从东二②号门穿过[东二餐厅](https://gdut.czy.ee/#view=东二餐厅&walk)能走到取餐台前。[东区商业中心](https://gdut.czy.ee/#view=东区商业中心&walk)可从门厅右侧上楼，到半层后折回二楼外廊。室内空间根据实拍和建筑轮廓补建，布局未经逐间测绘。
- 网页按需加载较轻的场景。高精度树木、实体护栏和立体字由专用构建流程生成，不会加入网页首屏。

从[西生活区东门](https://gdut.czy.ee/#view=生活西区东门&walk)往里走，左边是西三食堂。路口右转，过限高牌下的连廊，再向右进[西三宿舍](https://gdut.czy.ee/#view=西三宿舍&night&walk)旁的健身区。这个非官方项目在同一套校园空间数据上生成网页、Windows 轻量版与虚幻高精度场景。

[![从图书馆方向看教三、教五和工大创谷，虚幻引擎实机画面](docs/img/maker.jpg)](https://gdut.czy.ee/#view=工大创谷&walk)

从[工大创谷](https://gdut.czy.ee/#view=工大创谷&walk)登上平台，沿两列[白色拱棚](https://gdut.czy.ee/#view=中轴白棚&walk)往北走，可以穿过教三、教四与教五、教六之间的露天中轴。也可以从[图书馆](https://gdut.czy.ee/#view=图书馆&walk)拾级而上，进入采光顶下的中庭。

| [教学楼露天中轴](https://gdut.czy.ee/#view=中轴白棚) | [教六花径](https://gdut.czy.ee/#view=教六花径&walk) |
| --- | --- |
| ![楼间连廊与两列独立白棚](docs/img/quads.jpg) | ![花期的紫风铃木](docs/img/flowers.jpg) |
| [东一食堂正门](https://gdut.czy.ee/#view=东一正门&walk) | [广工通道南口](https://gdut.czy.ee/#view=广工通道南口) |
| ![东一食堂门廊](docs/img/food.jpg) | ![从教六天桥西望](docs/img/junction.jpg) |

| [图书馆 · 傍晚](https://gdut.czy.ee/#view=图书馆&sunset) | [文化活动中心](https://gdut.czy.ee/#view=文化活动中心) |
| --- | --- |
| ![图书馆傍晚，UE 场景](docs/img/dusk.jpg) | ![文化活动中心，UE 场景](docs/img/culture.jpg) |
| [南门 · 晴天](https://gdut.czy.ee/#view=南门) | [全校 · 街区背景](https://gdut.czy.ee/#view=全校) |
| ![大学城校区南门，UE 场景](docs/img/gate.jpg) | ![俯瞰校区与周边，UE 场景](docs/img/aerial.jpg) |

[西一沿街](https://gdut.czy.ee/#view=西一沿街&walk)可以看到体验馆和饭堂对面的一排店面。继续向西走过天桥，左手边是[西六](https://gdut.czy.ee/#view=阿里之门&walk)。沿着[下沉走道](https://gdut.czy.ee/#view=西六下沉走道&night&walk)可看到可可零食、驾校与文印店。再到三饭[东侧坡道](https://gdut.czy.ee/#view=西三食堂东侧坡道&walk)，沿围栏可以走到三号门旁的转角餐厅。[排球场](https://gdut.czy.ee/#view=排球场)北面保留了树木和弯曲的步道。

[东区东门](https://gdut.czy.ee/#view=生活东区东门&walk)在东一饭堂和东八附近，从广工一路顺着弯道往里走就是东苑三横路。还可以从[东区西门](https://gdut.czy.ee/#view=生活东区西门&walk)、[西区西门](https://gdut.czy.ee/#view=生活西区西门&walk)或[西区北门](https://gdut.czy.ee/#view=生活西区北门&walk)进入。西区西门过桥后，右手边是西四饭堂。

## 现在能玩什么

- **浏览器**　搜索 137 个校园地点和 9 个近景机位，旋转、缩放、俯瞰校区。点击「漫游」进入第一人称，按住鼠标左键拖动环顾。只有在漫游画面内单击才会锁定鼠标，按 Esc 释放。WASD 移动，Shift 加速，T 依次切换晴天、傍晚和夜景，M 返回地图。支持触屏移动和环顾。
- **Windows 轻量版**　Godot 4.7，20 个起点，支持地图跳转、步行碰撞、脚步声和画质切换。
- **虚幻版**　UE 5.9 第一人称原型，40 个起点，包含晴天、傍晚和夜景三个关卡。Windows 启动器可独立选择画质、输出分辨率、渲染比例、帧率上限和显示模式。当前是单机漫游，联机校园生活仍在构想中。

网页版按位置加载近景、步行碰撞及高清地表。[分区规则、性能预算和复测方法](docs/web.md)可以帮助定位加载与画质问题。

## 第三人称和单车

在虚幻客户端或网页漫游中按 V 切换第一、第三人称。在平坦空地按 F 取车，再按一次还车。骑行时按 W 加速，A / D 转向，S 或空格刹车，Shift 加速，B 轮换 12 种外观。鼠标可独立环顾，网页也可点右上角按钮。路边停放的单车属于场景陈设。

[车型参考与制作说明](docs/cycles.md)

## 从源码开始

使用 Python 3.11、Node.js 24 和支持中文的字体。Linux 可安装 `fonts-noto-cjk`。在已激活的 Python 虚拟环境中运行以下命令。

```sh
python -m pip install -r requirements.txt
npm ci --ignore-scripts
npm run build
npm run serve
```

打开 [本地预览](http://127.0.0.1:4173/)。第一次构建会下载并校验 Poly Haven 材质。运行 `npm test` 进行发布测试和浏览器漫游测试，需要 Chrome 或通过 `CHROME_BIN` 指定浏览器。

| 目录 | 内容 |
| --- | --- |
| [source](source/) | Three.js 网页、模型生成器、碰撞、材质、Blender 和 UE 转换工具 |
| [data](data/) | 校区相对坐标、建筑轮廓、路网、[校外背景](data/NOTICE.md)和材质下载清单 |
| [game](game/) | Godot 轻量版源码和资源烘焙工具 |
| [Unreal](Unreal/) | UE 工程、第一人称模板准备、导入、渲染、验证和打包脚本 |
| [deploy](deploy/) | 生产环境发布、校验及回滚 |
| [.github/workflows](.github/workflows/) | 拉取请求测试及 main 自动部署 |

## 一起把校园做准

可以从[勤奋广场](https://gdut.czy.ee/#view=勤奋广场)开始，也可以直接搜楼名。发现偏差时，请说明站在哪里、面朝哪里、看到的差异和大致日期。有权限分享的实拍很有帮助，请先遮挡人脸、车牌和私人信息。

[![网页版的勤奋广场](docs/img/map.jpg)](https://gdut.czy.ee/#view=勤奋广场)

模型参考[规划公示图](https://ghzyj.gz.gov.cn/attachment/7/7699/7699507/9930141.pdf)、[校方命名公告](https://www.gdut.edu.cn/info/1715/23413.htm)和[校方图库](https://photo.gdut.edu.cn/xyfg/dxcxq/qblb.htm)。楼高、立面背侧、植被、室外设施和局部高差含估计值，校园也在持续变化。主要开放室外和入口区域，不用于导航、工程或测绘。

## 素材与权利

校外背景采用 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)、Overture Maps 和 [Q. Shi 等](https://doi.org/10.5281/zenodo.8174931) 的地理数据。[校外背景数据库及许可](data/NOTICE.md)与项目代码分开管理。

本仓库公开项目源码，未指定开源许可证。保留各自作者的权利。Poly Haven 植被、贴图和天空使用 [CC0 素材](https://polyhaven.com/license)。[Three.js](preview/Three-LICENSE.txt) 和 [three-mesh-bvh](preview/BVH-LICENSE.txt) 的声明随站点发布。虚幻引擎和模板由开发者通过本机合法安装取得，适用 [Unreal Engine 条款](https://www.unrealengine.com/eula/unreal)。不随仓库分发引擎、校方实拍原件或系统字体。

# 广工大学城 · 校园漫游

[进入校园](https://gdut.czy.ee/)　[低负载模式](https://gdut.czy.ee/#eco)　[社区讨论](https://github.com/FoyonaCZY/GDUT-Campus/discussions)　[地图纠错](https://github.com/FoyonaCZY/GDUT-Campus/issues/new/choose)　[路线图](docs/roadmap.md)　[场景校对](docs/visuals.md)　[构建和部署](docs/build.md)

从南门出发，沿着共享平台往北走，到图书馆看湖边的落日。这个非官方项目用同一份校园几何数据生成网页版、Windows 轻量版和虚幻引擎场景。

[![从团结湖东岸看向图书馆，Windows 轻量版实机画面](docs/img/lake.jpg)](https://gdut.czy.ee/#view=团结湖)

本轮更新了团结湖步道、跨水步桥、教学楼外梯和食堂入口。可以从[团结湖](https://gdut.czy.ee/#view=团结湖)进入漫游体验倒影，或沿[教六](https://gdut.czy.ee/#view=教学六号楼)旁的过街天桥走到道路另一侧。校外建筑仅供远眺。

| [图书馆 · 傍晚](https://gdut.czy.ee/#view=图书馆) | [文化活动中心](https://gdut.czy.ee/#view=文化活动中心) |
| --- | --- |
| ![图书馆傍晚，UE 场景](docs/img/dusk.jpg) | ![文化活动中心，UE 场景](docs/img/culture.jpg) |
| [南门 · 晴天](https://gdut.czy.ee/#view=南门) | [全校 · 街区背景](https://gdut.czy.ee/#view=全校) |
| ![大学城校区南门，UE 场景](docs/img/gate.jpg) | ![俯瞰校区与周边，UE 场景](docs/img/aerial.jpg) |

## 现在能玩什么

- **浏览器**　搜索 93 个校园地点，旋转、缩放、俯瞰校区。点击「漫游」进入第一人称，按住鼠标左键环顾。WASD 移动，Shift 加速，T 切换光照，M 返回地图。
- **Windows 轻量版**　Godot 4.7，16 个起点，支持地图跳转、步行碰撞、脚步声和画质切换。
- **虚幻版**　UE 5.9 第一人称原型，包含白天和傍晚两个关卡、校园材质、实例化植被、灯光、湖岸边界和 Windows 启动器。当前是单机漫游，联机校园生活仍在构想中。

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

本仓库公开项目源码，未指定开源许可证。保留各自作者的权利。Poly Haven 贴图和天空使用 [CC0 素材](https://polyhaven.com/license)。[Three.js](preview/Three-LICENSE.txt) 和 [three-mesh-bvh](preview/BVH-LICENSE.txt) 的声明随站点发布。虚幻引擎和模板由开发者通过本机合法安装取得，适用 [Unreal Engine 条款](https://www.unrealengine.com/eula/unreal)。不随仓库分发引擎、校方实拍原件或系统字体。

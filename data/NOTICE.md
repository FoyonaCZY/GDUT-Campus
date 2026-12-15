# 校外背景数据

校区外围地理轮廓使用 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) 和 [Overture Maps Foundation](https://docs.overturemaps.org/attribution/) 的 Buildings、Base 和 Transportation 数据，版本 2026-11-18.0。楼栋数据还包含 Qian Shi 等人的 [East Asian Buildings](https://doi.org/10.5281/zenodo.8174931)，该原始数据采用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。

[可下载的校外背景数据库](https://github.com/FoyonaCZY/GDUT-Campus/blob/main/data/surroundings.json) 采用 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/)。该文件已裁剪、简化并转换到场景局部坐标，坐标以半米为单位，两个水平轴分别向东和向南。生成过程不保留门牌、地址或个人信息。校区内建筑和游戏代码独立维护。

渲染中用这些轮廓作为场景背景，部分高度依据公开属性，其余楼高、窗格、植被和道路宽度为视觉估算。外景不参与步行碰撞，也不用于导航。

Surrounding scenery contains modified data from [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) and Overture Maps, available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/). Building data includes [Qian Shi et al., Zenodo (2023)](https://doi.org/10.5281/zenodo.8174931), licensed under CC BY 4.0. The background extract is clipped, simplified and transformed into local coordinates. [Source database](https://github.com/FoyonaCZY/GDUT-Campus/blob/main/data/surroundings.json).

## 人物来源

面部、手和四肢的基础几何来自 [MakeHuman Community HM08](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data)，皮肤色彩采样自 [MakeHuman 系统素材包](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html)。两者按 [CC0](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.ASSETS.md) 适配。发型、花饰、校服、步行与骑行姿态在项目中生成。没有使用真人照片做皮肤贴图。

## 餐饮和建筑细节

饮品与餐食展示使用本项目生成的九宫格商品图和独立的矢量文字。店铺名称用于标示参照地点。餐厅深处、商业中心内部、室内陈设及部分窗景按校园环境补建。菜单、档口布置和营业状况不代表现场信息。原始实拍、个人信息和可扫描的支付码均未随项目分发。

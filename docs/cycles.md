# 校园骑行

虚幻与网页漫游共用一套以米为单位的参数化模型。V 在步行时切换第一、第三人称。到平地按 F 取车，再按 F 下车并回到原视角。W 蹬车，Shift 加速，松开 W 滑行，A / D 转向，S 或空格刹车。鼠标可绕车查看。B 依次切换车型。网页触屏用左侧拖动控制车速与转向，右侧环顾。

网页路边停车使用五种实例化模型。虚幻近景用 12 种停放模型，骑行时单独加载可动模型。当前支持在空地直接取还车，停车位尚未逐辆绑定。车辆外观按下列资料和校园照片作近似设计，部分结构组合和名称为游戏设计，未对实车进行扫描或尺寸测量。三组车使用相同的骑行参数。

| 系列 | 四种外观 | 参考线索 |
| --- | --- | --- |
| 哈罗 / 哈啰 | 经典双梁、蓝圈低跨、城市通勤、变速运动 | [品牌沿革](https://hellobike.com/about-history.html)与[变速单车报道](https://finance.sina.com.cn/wm/2026-11-17/doc-inizaitt1560325.shtml) |
| 美团 | MTC2.0 黑筐、C2.9 黄筐、白黄运动、2026 减震 | [运动款的前白后黄配色](https://www.51ldb.com/shsldb/cj/content/0195d163f97ec0010000d7c90f012edc.html)与[减震前叉、加厚座垫](https://sghexport.shobserver.com/html/baijiahao/2026/04/02/1729660.html) |
| 青桔 | 初代直梁、小轮轻骑、加宽车筐、深筐稳骑 | [广州投放](https://huacheng.gz-cmc.com/pages/2025/08/28/SF1432055911c74044ece84a6593457d.html)与[新一代深筐](https://www.fjdaily.com/app/content/2026-02/11/content_3893902.html) |

## 美团单车对照

黑筐与黄筐款依据用户提供的整车前、侧、后三向参考区分。黑筐使用五组双肋铸轮、白前叉与黑色后挡泥板，黄筐使用交叉细辐条与黄白低跨梁。新款按部件图制作银色前叉桥、分段套筒、宽掌托、中央手机托与带压纹的鞍面。相对黄筐参考款，2026 款鞍座加宽 30 毫米、车筐加深 15 毫米。部件均为外观还原，前叉行程和座杆高度没有接入物理模拟。

## 轮廓与截面

`source/bike_shapes.js` 以连续截面构造弯梁、后叉、前叉、马鞍面和冲压挡泥板，筐丝按圆角筐口的弧长等距布置。停放与骑行使用同一组轴距和轮径。轮罩号码为生成的装饰编号，不对应真实车辆。

## 近距离检查

2026 款的前叉、座垫和掌托由 `source/precision.js` 生成。商品标识仅用于辨识外观。虚幻和网页都读取几何顶点携带的粗糙度及金属度。运行 `node tools/closeup.mjs` 后，可在装有 bpy 和 NumPy 的环境用 `python tools/product_views.py` 离线渲染该车的近景。脚本读取实际导入虚幻的 StreetCycle07，不会单独替换为展示用模型。渲染光源、相机和地面与实时场景不同。

## 维护

- 在 `source/cycles.js` 编辑车架参数、车轮、前叉、踏板和人物。正 X 向前，正 Y 向左，正 Z 向上。脚踝和手腕跟随踏板与握把，肘膝通过两段骨骼反解定位。
- 网页使用 `source/mobility.js`。离开漫游会释放活动模型。低配模式减少圆周分段数。
- 运行 `node tools/bake_cycles.mjs` 将部件和动作写入 `Unreal/GDUTWalk/Content/Cycles`。虚幻端使用厘米、反向横轴。每种车保存 64 个踏板相位与三个转角样本，车轮按实际位移转动。
- `node --test tests/cycles.test.mjs tests/walk_stream.test.mjs` 检查车轮接地、双脚位置、关节变换、步行和西六路面。步行测试依赖已完成的网页构建。
- 开发版客户端加 `-CycleTest=0` 至 `-CycleTest=11` 可在起点执行短距离骑行、转向、侧面观察与下车检查。

## 人物

角色采用成人比例。面部、手和四肢的几何来自 MakeHuman HM08，保留原拓扑的面部特征，将肤色按 UV 采样到顶点。头、侧马尾和两种衣摆分别跟随骨骼。步行和骑行共用一套关节接口。顶点色不包含真人照片。来源与授权见 [数据说明](../data/NOTICE.md)。

日常构建直接读取已拟合的 `source/student_data.js`。如需重新拟合，取得 [MakeHuman 数据目录](https://github.com/makehumancommunity/makehuman/tree/a8bc2d54ff0ac92e78ff71431b1023eda42bf482/makehuman/data) 和 [系统素材压缩包](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html)，在仓库根目录用装有 NumPy 和 Pillow 的 Python 运行 `python tools/fit_student.py <数据目录> <系统素材包.zip>`，再执行骑行烘焙命令。

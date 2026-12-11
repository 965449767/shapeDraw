# Changelog

## 0.5.0 — 2026-12-12

### 新增
- **开放轮廓（Open Outline）**：面板开关或绘制中按 `O`。2 个点按 Enter 即可结束，得到一条
  不填充、不封口的贝塞尔曲线；3 个点以上可画开放折线 / 开放曲线。开放轮廓的高度沿 Z 出带状面，
  倒角出圆管。输出自动锁定为曲线；网格 / 合并 / 切割会自动降级并提示。
- `Edit Outline`（E）支持开放轮廓：开放曲线重新编辑后仍是开放曲线。
- 形状参数补全（侧栏面板 + 绘制中可调）：
  - Rectangle：`corner` 圆角、`chamfer` 切角、`slant` 斜切、`top_width` 上宽、`apex` 顶点位置
  - Circle / Ellipse：`aspect` 长宽比
  - Polygon / Star：`sides` 顶点数、`inner` 内径（交替顶点到中心距离）、`spin` 旋转、`round` 顶点圆角
  - Cog / Petals：`lobes` 数量、`depth` 深度、`lobed_top` 顶部圆度、`lobed_valley` 谷底圆度
- 绘制中 `Tab` 切换 `Shift+滚轮` / `[ ]` 所调的参数；鼠标旁浮字显示全部参数（当前项带 `[]`）。

### 移除（都能用参数精确复现，见 tests/test_new.py）
| 0.4.0 | 0.5.0 |
| --- | --- |
| Rounded Rectangle | Rectangle，`corner` 圆角 |
| Slot | Rectangle，`corner` 100% |
| Circle | Circle / Ellipse，`aspect` 100% |
| Ellipse（拖框） | Circle / Ellipse，中心→半径 + `aspect` |
| Triangle | Rectangle，`top_width` 0% |
| Right Triangle | Rectangle，`top_width` 0% + `apex` −100% |
| Trapezoid | Rectangle，`top_width` 40% |
| Parallelogram | Rectangle，`slant` 40% |
| Diamond | Rectangle，`chamfer` 100% |
| Star | Polygon / Star，`sides` 10 + `inner` 50% |
| Cog | Cog / Petals，`lobed_top` 34% + `lobed_valley` 36% |
| Flower | Cog / Petals，`lobed_top` 100% + `lobed_valley` 0% |

### 修复 / 优化
- 圆角矩形原来用绝对长度（米）做圆角，小图形上调了看不出变化、被夹到短边一半；改为按短边百分比。
- 齿数上限 256 → 128（256 齿时每次鼠标移动要重算约 1000 控制点 × 12 采样）。
- 二点轮廓按 Enter 不再毫无反应：会提示再点一个点，或按 `O` 画开放曲线。
- 形状选择是场景级偏好：旧文件打开时若记住的是已删除的形状，会回到 Outline（对象本身不受影响）。

### 测试
- 保留的 10 个形状与 0.4.0 **逐点完全一致**（坐标、把手、smooth 标记全等）。
- 删掉的 12 个形状用新参数**逐点复现**。
- 端到端：2 点开放曲线 / 高度与倒角 / 开放+Mesh 降级 / 开放+Join 降级 / 3 点仍出实体 / 重新编辑。
- 78 项一致性检查（枚举、菜单、提示、滚轮参数、属性表全部对齐）。
- 在 Blender 4.0.2 无头环境跑通；插件本体要求 4.2+。

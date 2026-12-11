# Shape Draw 0.5.0 升级说明

一句话：**两个问题都修好了**——现在能画两点的基础曲线；预设从 24 个精简到 14 个，删掉的 12 个全部能用新参数一模一样做出来，参数也补齐了。

- 安装包：`add-on-shape-draw-v0.5.0.zip`（与本说明同目录；仓库里在 `dist/`）
- 形状对照图：`形状对照-旧版vs新版.png`（蓝色=0.4.0，橙色=0.5.0，成对排列）
- 测试脚本：开发工作区里的 `tests/`（用本机 Blender 4.0.2 无头跑，全部 PASS）

---

## 一、问题 1：只能画三点面 → 现在能画两点曲线

**原因**（三处硬性要求 ≥3 点）：`execute()` 里 `len(pts) < 3` 直接取消、闭合判定同样要 3 点、`build_curve()` 永远 `use_cyclic_u = True`（强制闭合）。所以画两点按 Enter 完全没反应。

**现在**：

1. 侧栏面板勾 **Open Outline**，或绘制中按 **O**
2. 点两点 → **Enter** → 得到一条普通的贝塞尔曲线（不填充、不封口），大纲视图里是 `Curve`
3. 开放曲线照样能调**高度**（沿 Z 出带状面）和**倒角**（变圆管）
4. 三点以上也能画开放折线 / 开放曲线；`H` 还能再加一条独立的线（同一对象里的多段）
5. 按 `E` 重新编辑开放曲线，它仍然是开放的（不会被强行闭合）
6. 关着 Open 时，画两点按 Enter 会提示「再点一个点闭合，或按 O 画开放曲线」，不再静默无反应

**会自动降级的组合**：开放轮廓选了 Mesh 输出、或 Attach = Join/Cut，都会改成曲线并在状态栏提示一句。

---

## 二、问题 2：预设重复 → 24 个精简为 14 个

实测确认过的重复（在 Blender 里逐形状对比坐标）：

| 0.4.0 的重复项 | 实际情况 |
| --- | --- |
| Slot 胶囊 | 和「圆角矩形圆角拉满」**坐标完全相同** |
| Star 星形 | 就是「多边形顶点数×2 + 交替内外半径」 |
| Circle | 正方形框下和 Ellipse 生成点完全一致 |
| Gear / Flower | 同属「交替半径环」，一个是圆齿、一个是圆瓣 |
| Triangle / RightTriangle / Trapezoid / Parallelogram / Diamond | 都是「矩形改 4 个角」 |

### 现在的 14 个预设

```
Basic     ：Outline、Rectangle、Circle/Ellipse、Semicircle、Text
Polygons  ：Polygon/Star、Cog/Petals、Cross、Heart
Brackets  ：L Bracket、T Section、Channel、Chevron、Arrow
```

### 每个形状的参数（面板里全都有，绘制中也能调）

| 形状 | 参数 |
| --- | --- |
| Rectangle | `Corner` 圆角 %、`Chamfer` 切角 %、`Slant` 斜切 ±%、`Top Width` 上宽 %、`Apex` 顶点位置 ±% |
| Circle / Ellipse | `Aspect` 长宽比 %（100% = 正圆） |
| Polygon / Star | `Sides` 顶点数、`Inner` 内径 %（交替顶点到中心的距离）、`Turn` 旋转角、`Round` 顶点圆角 % |
| Cog / Petals | `Lobes` 数量、`Depth` 深度 %、`Top` 顶部圆度 %、`Dip` 谷底圆度 % |
| Semicircle / Heart | 无额外参数 |
| Cross / L / T / Channel / Chevron | `Thickness` 臂厚 % |
| Arrow | `Shaft` 杆粗 % |

**绘制中怎么调**（不用切回去改面板）：

- **滚轮 / `+` `-`**：数量（顶点数、齿数）
- **Shift+滚轮 / `[` `]`**：当前那个参数
- **Tab**：把「当前参数」切到下一个（`[ ]` 会跟着走）
- 鼠标旁的浮字会显示全部参数，当前那个带 `[]`

### 旧 → 新 对照（删掉的形状怎么找回来）

| 0.4.0 | 0.5.0 里等效做法 |
| --- | --- |
| Rounded Rectangle | Rectangle，`Corner` 25% |
| Slot | Rectangle，`Corner` 100% |
| Circle | Circle / Ellipse，`Aspect` 100% |
| Ellipse | Circle / Ellipse，中心→半径后再调 `Aspect` |
| Triangle | Rectangle，`Top Width` 0% |
| Right Triangle | Rectangle，`Top Width` 0% + `Apex` −100% |
| Trapezoid | Rectangle，`Top Width` 40% |
| Parallelogram | Rectangle，`Slant` 40% |
| Diamond | Rectangle，`Chamfer` 100% |
| Star（5 角） | Polygon / Star，`Sides` 10、`Inner` 50% |
| Cog（齿轮） | Cog / Petals，`Lobes` N、`Depth` 20%、`Top` 34%、`Dip` 36% |
| Flower（花瓣） | Cog / Petals，`Lobes` 6、`Depth` 35%、`Top` 100%、`Dip` 0% |

> 这 12 个等价关系都有自动化测试逐点比对，见 `tests/test_new.py`。

---

## 三、顺带修掉的问题

1. **圆角曾用「米」当单位**：原来 `Corner Radius` 是绝对长度，画小图形时半径被夹到短边一半、怎么调都看不出变化；现在改成短边百分比。
2. **齿数上限 256 太重**：256 齿时每次鼠标移动要重算约 1000 控制点 × 12 采样（约 2.4 万顶点），实测默认 12 齿就已经 624 顶点/帧。上限改为 128。
3. **旧文件的形状选择**：形状是「场景级」偏好，如果旧文件记住的是已删除的形状名，打开时会回到 Outline。**已经画出来的对象完全不受影响。**
4. 文档里的快捷键说明、版本号（manifest 与 `bl_info` 同步到 0.5.0）一起更新。

---

## 四、安装

**Blender 4.2+（推荐）**：编辑 › 偏好设置 › 扩展 › 右上角下拉 › **从磁盘安装** → 选 `add-on-shape-draw-v0.5.0.zip`。同 ID 会覆盖 0.4.0。

**手动方式**：把 zip 解压出的 4 个文件放进 `<Blender配置>/scripts/addons/shape_draw/`。

装完重启 Blender；3D 视图按 `N`，在「工具」页签里能看到 **Draw Shape**。

---

## 五、装好后请点这几下（我这边无头环境点不了界面）

1. `Q` 菜单：只有三列，Basic 5 个 / Polygons 4 个 / Brackets 5 个（共 14）
2. **两点曲线**：随手点两点 → `Enter` → 出现一条曲线（大纲视图类型是 Curve，不是 Mesh）；再拖高度 / 加倒角试试
3. 面板勾上 **Open Outline** 再画两点：同样 Enter 就结束；取消勾选后画两点按 Enter，应弹出「Two points…」提示
4. **Rectangle**：滚轮把 `Corner` 推到 100% → 胶囊；`Tab` 切到 `Chamfer` 推到 100% → 菱形；再切到 `Top Width` 推到 0% → 三角
5. **Polygon / Star**：滚轮 `Sides` 10，`Tab` 到 `Inner` 50% → 五角星；`Tab` 到 `Round` 加圆角
6. **Cog / Petals**：默认是齿轮；`Tab` 到 `Top` 100% + `Dip` 0% → 花瓣
7. `E` 重新编辑刚才那条开放曲线：点仍然能拖，关掉后还是开放曲线

---

## 六、已知变化 / 注意

- **椭圆的手感变了**：0.4.0 的 Ellipse 是「拖一个框填满它」；现在和圆合并后是「点中心 → 拖半径」+ `Aspect` 调扁。理由是要保留 `C` 快捷键和「输入精确半径」。
- 开放轮廓不能做网格 / 布尔合并 / 切割（会降级成曲线并提示）。
- 反过来：把 0.5.0 存的开放曲线用 0.4.0 打开，0.4.0 不认识「开放」标记，会把它当闭合曲线处理。

## 七、怎么回滚

装回原来的 `add-on-shape-draw-v0.4.0.zip` 即可（我把原始包完整保留着，未改动）。

---

## 八、我做了哪些验证（脚本都在 `tests/`）

| 测试 | 内容 | 结果 |
| --- | --- | --- |
| `test_new.py` | 保留的 10 个形状与 0.4.0 **逐点完全一致**；删掉的 12 个用新参数**逐点复现**；新形状网格闭合、无非流形边；开放曲线构建；存盘往返 | PASS |
| `test_e2e.py` | 直接驱动 `execute()`：2 点开放曲线落地为 Curve、高度/倒角生效、开放+Mesh 自动降级、开放+Join 不破坏目标、3 点仍出实体 5 面、单点被拒、重新编辑保持开放 | PASS |
| `test_consistency.py` | 78 项：每个形状的 count/参数属性都存在、枚举与菜单一一对应、提示文案、Tab 切换、默认值 | PASS |

环境：本机 Blender 4.0.2（插件要求 4.2+，但几何与注册在 4.0.2 上可用）。**受限于无头环境，鼠标点按的交互手感没法自动测**，所以上面第五节需要你花一分钟确认。

参考基线：`tests/baseline.json` 是改动前 0.4.0 全部 23 个形状的坐标/网格指纹。

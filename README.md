# Shape Draw 0.5.0

Blender 里"点几下画一个二维轮廓，再一把拉成实体"的插件。这个 0.5.0 是 **DevTomUK 的
[Shape Draw](https://github.com/DevTomUK/shape-draw) 0.4.0** 的改版，修了两个问题并把预设重新参数化：

- **能画两点的基础曲线**：原来强制三点面、曲线永远闭合；现在开放轮廓点两下按 Enter 就是一条曲线
  （不填充、不封口），拉高度出带状面、加倒角出圆管。
- **预设去重 24 → 14**：删掉的 12 个（Rounded、Slot、Circle、Triangle、Right Triangle、
  Diamond、Parallelogram、Trapezoid、Star、Cog、Flower、Ellipse）全部能用新参数
  **逐点复现**，参数也补齐了（顶点数、内径、旋转、圆角、切角、斜切、上宽、顶点位置、齿形圆度）。
- 保留的 10 个形状与 0.4.0 **逐点完全一致**——已画好的对象重新编辑不会变形。

## 安装

Blender 4.2+ → 编辑 › 偏好设置 › 扩展 › 右上角下拉 › **从磁盘安装** → 选
`dist/add-on-shape-draw-v0.5.0.zip`。

或把 `shape_draw.py`、`__init__.py`、`blender_manifest.toml`、`LICENSE` 放进
`<Blender 配置>/scripts/addons/shape_draw/`。

## 用法速览

| 形状 | 参数（面板里都有，绘制中也能调） |
| --- | --- |
| Rectangle | `Corner` 圆角、`Chamfer` 切角、`Slant` 斜切、`Top Width` 上宽、`Apex` 顶点位置 |
| Circle / Ellipse | `Aspect` 长宽比（100% = 正圆） |
| Polygon / Star | `Sides` 顶点数、`Inner` 内径（交替顶点到中心）、`Turn` 旋转、`Round` 顶点圆角 |
| Cog / Petals | `Lobes` 数量、`Depth` 深度、`Top` 顶部圆度、`Dip` 谷底圆度 |
| Cross / L / T / Channel / Chevron | `Thickness` 臂厚 |
| Arrow | `Shaft` 杆粗 |

绘制中：**滚轮**改数量，**Shift+滚轮 / `[ ]`** 改当前参数，**Tab** 切到下一个参数，
鼠标旁浮字显示全部参数（当前项带 `[]`）。**`O`** 切换开放轮廓。

旧形状怎么找回来、每个参数具体是什么，见
[docs/Shape-Draw-0.5.0-升级说明.md](docs/Shape-Draw-0.5.0-升级说明.md)，
以及对照图 [docs/形状对照-旧版vs新版.png](docs/形状对照-旧版vs新版.png)。

## 目录

```
shape_draw.py            插件本体（单文件）
__init__.py              Blender 扩展入口
blender_manifest.toml    扩展清单（id / version / blender_version_min）
dist/                    打包好的、可直接安装的 zip
docs/                    升级说明与新旧形状对照图
tests/                   无头回归测试（Blender --background）
CHANGELOG.md             0.5.0 改动明细与旧→新对照表
```

## 测试

```sh
sh tests/run_tests.sh              # 用 blender 命令
BLENDER=/path/to/blender sh tests/run_tests.sh
```

| 脚本 | 验的是什么 |
| --- | --- |
| `tests/test_new.py` | 保留的 10 个形状与 0.4.0 逐点一致；删掉的 12 个用新参数逐点复现；网格闭合；开放曲线构建与存盘往返 |
| `tests/test_e2e.py` | 直接驱动算子 `execute()`：2 点开放曲线落地、高度/倒角、开放+Mesh/Join 降级、3 点出实体、单点被拒、重编辑保持开放 |
| `tests/test_consistency.py` | 78 项表一致性：枚举 / 菜单 / 提示 / 滚轮参数 / 属性表 / 默认值 |

`tests/baseline.json` 是 0.4.0 全部 23 个形状的坐标与网格指纹，用来做逐点比对。

## 许可与来源

- 原插件：Shape Draw 0.4.0，作者 DevTomUK，GPL-3.0-or-later。
- 本改版同样以 **GPL-3.0-or-later** 发布，见 [LICENSE](LICENSE)。

# 清华大学校园三维模型

照着公开照片、卫星图和 OpenStreetMap 数据做的清华大学整个校园，可以在网页里走、骑车、轮滑，换季节和昼夜，进一些室内。建筑、树木、雕塑、车和人由 `blender/` 里的 Python 脚本在 Blender 中生成，网页用 three.js 显示，由 Bun 提供服务。

线上版本：<https://tsinghua.ai-space.me>

**这是个人制作的非官方作品，与清华大学没有隶属关系。**

## 运行网页

```bash
bun install
```

```bash
bun web/server.ts
```

然后打开 <http://localhost:5188>（端口可以用 `PORT` 改）。只克隆仓库还看不到校园：网页要用 `web/public/` 里的模型和贴图，它们不在仓库里，见下文。

想直接看效果，请打开上面的线上版本。

类型检查：`bunx tsc --noEmit -p .`

## 目录

| 目录 | 内容 |
|---|---|
| `blender/` | 建模、烘焙、导出脚本。`kit.py`、`zkit.py`、`inkit.py`、`sckit.py` 是公用工具；`z_*` 分区建筑，`b_*` 重点建筑，`in_*` 室内，`a_*` 树木、车、人等物件，`sc_*` 雕塑，`lay_*` 铺地面、树和小物件 |
| `web/` | 网页代码和它的测试、碰撞数据生成、打包脚本 |
| `data/` | 校园轮廓、地面、树、物件的位置，雕塑网格（`data/sculpt/`） |
| `research/` | 每栋楼、每件东西的考证笔记，照片索引 |
| `tex/` | 贴图脚本，以及找不到生成脚本的那部分贴图 |
| `ref/` | 只有照片出处（`CREDITS.txt`）和少量量出来的数据 |
| `video/` | 漫游视频的拍摄、剪辑、配乐脚本 |
| `flows/` | 做模型时用的任务说明，代码注释里引用的约定和修正清单 |

做法和约定写在 [BRIEF.md](BRIEF.md)（总说明）、[BUILD.md](BUILD.md)（整个校园）、[IN_BRIEF.md](IN_BRIEF.md)（室内）、[SCULPT.md](SCULPT.md)（雕塑）、[RESEARCH.md](RESEARCH.md)（考证）。

## 不在仓库里的东西

| 内容 | 原因 | 怎么得到 |
|---|---|---|
| `web/public/` 网页用的模型和贴图 | 体积大，是生成物 | 见下面的步骤 |
| `ref/` 里的照片 | 别人的作品 | 按各目录 `CREDITS.txt` 的链接找；维基共享资源的可以用 `research/commons.py get` |
| `research/sat.jpg` 卫星图 | 别人的作品 | `python3 research/sat.py` |
| `tex/` 里能重新生成的贴图 | 体积大 | `blender/textures.py`、`a_groundtex.py`、`b_*_tex.py`、`seasons.py`、`tex/*_make.py`；树皮和树叶由 `a_trees_*.py`、`plants.py` 生成，部分室内贴图由对应的 `in_*.py` 生成 |
| `archive/`、`renders/`、`out/` | 旧版本、样张、缓存 | 不公开 |
| `research/bdpano.py`、`research/bpano.py` | 查看街景的小工具，笔记里提到过，用的不是公开接口 | 不公开 |

## 重新生成网页模型

需要 Blender 5.2，以及装了 numpy、pillow、shapely 的 Python（用 `PY` 指定）。大致顺序：

1. 先生成 `tex/` 里缺的贴图。
2. `./bake_stale.sh`：铺地面、树和物件，把改过的模块烘焙到 `out/cache/`。
3. `./export_web.sh`：导出网页用的模型；`blender/webtex.py` 导出贴图，`blender/routes.py` 生成人和车的路线。
4. `blender -b -P blender/in_export.py -- in_auditorium`：逐间导出室内。
5. `bun web/walls_make.ts`：生成碰撞数据。

各脚本开头的说明写了用法。这套步骤没有在一份全新的克隆上从头跑过。脚本主要在 macOS 上用过：部分招牌文字用了 macOS 自带的字体，换系统要改字体路径。

## 许可

- 代码、脚本、程序生成的贴图和文档：[MIT](LICENSE)。
- `data/` 里的建筑轮廓、道路、水面等来自 [OpenStreetMap](https://www.openstreetmap.org/copyright)，© OpenStreetMap 贡献者，按 [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) 使用。
- 参考照片不在仓库里，作者和许可列在 `ref/**/CREDITS.txt`；`research/photos.json` 是维基共享资源的照片索引，照片的权利属于各自作者。
- 校名、校徽、题字，以及校园里的雕塑和建筑设计，权利属于各自的权利人。MIT 许可只覆盖本项目自己的工作，不包括这些内容。商用雕塑模型（`data/sculpt/`）前请自行确认授权。

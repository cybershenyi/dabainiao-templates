# 拼图与工作汇报模板

Android 的「拼图 → 工作汇报 → 模板 → 在线更新拼图模板」读取本仓库 main 分支的 [reports/index.json](index.json)。更新目录不需要重新安装支持相应布局的客户端。

## 发布一版

1. 在现有目录上编辑。保留 schema 为 1，递增整个目录的 version。同版本禁止替换内容。
2. 保留已发布条目的 id，检查名称和 id 唯一，目录包含 1 至 24 款。预览一列、三列、横竖混排和最后一行未填满的情况。
3. 推送后从手机点在线更新，核对预览和导出。离线、格式错误或降版时保留已有可用模板。

| 字段 | 用途 |
| --- | --- |
| id、name | 稳定标识和最多 18 字的显示名 |
| color | 十六进制 RGB 色，例如 `#155C78` |
| layout、columns、spacing | 基础表头 double 或 simple，1 到 3 列，间距 1 到 3 |
| header | 扩展表头 double、simple、band 或 split |
| gridColumns | 扩展列数 1 到 4，老版本读取 columns |
| grid | original 保留原比例，portrait 统一竖格，square 方格，hero 首图通栏 |
| heading | 默认汇报标题，最多 18 字 |

模板中只保存样式与默认标题。用户照片、姓名、地点和品牌图片留在本机。扩展字段需要支持它们的客户端，旧版按基础字段渲染。

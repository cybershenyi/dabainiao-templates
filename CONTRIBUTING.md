# 制作第一款水印

## 用手机选择水印

打开水印选择器里的「在线模板」。选择分类，下载一款并点「使用」，回到水印选择器检查预览，再点「使用此样式」。需要改内容时，点图上的水印进入编辑页。开关决定字段是否显示，固定元素仍按原模板排版。

如果版本要求手动设置 GitHub 来源，请填 `cybershenyi/dabainiao-templates`。旧版目录只提供兼容的画框。支持完整目录的版本还能使用本机布局预设。库有更新时，刷新目录并下载新版。已有照片、收藏和个人设置不会被远程批量改写。

## 零基础练习

1. [下载 001 离线编辑器 Beta 1](https://raw.githubusercontent.com/cybershenyi/dabainiao-templates/main/editor.html) 到电脑，保存为 editor.html，用浏览器打开。也可以从仓库下载 ZIP 并解压后双击。编辑器离线工作。页面顶部的 Beta 1 是编辑器版本，表单中的「模板版本号」由作者维护。
2. 把模板 ID 改为自己的英文短名，例如 river-notes。给它起中文名，第一版填 1。
3. 第一排选「自定文字」并输入「漫游手记」。第二排选「镜头参数」，第三排选「时间和地点」。如果不想显示镜头，第二排选「隐藏」。不要把真实家庭地址或照片放进投稿。
4. 在每排右侧的「字体」里试试第一排选「人文宋 75」、第二排选「等宽数字」、第三排保留「模板默认」。隐藏行和品牌标志不显示字体菜单。换回「模板默认」就能恢复原排版。
5. 下载 JSON 和 PNG，两个文件的名字都要和模板 ID 一致。想继续改时，重新导入 JSON。可对照[示例文件](examples/my-first-frame.json)。
6. PNG 用于列表预览。手机根据 JSON 和照片数据排版。网页预览中的示例时间、字体和标志不保证和手机成片一致。

## 每排单独选字体

手机需要支持分排字体的新版相机。选择「模板默认」时不写入字体参数，旧模板无需修改。自选字体的模板只进入新版目录。电脑没有相同字体时会用近似字体，PNG 保留电脑预览，SVG 记录字体名称和模板参数。字体文件不会跟随模板上传。等宽和 Janna 适合数字或英文，中文可能由系统补字。

手写 JSON 时在 frame 中加入 row1Font、row2Font 或 row3Font。0 为模板默认，1 为系统黑体，2 为黑体加粗，3 为等宽数字，4 和 5 分别为人文宋 55、75，6 为 OPPO Sans，7 和 8 分别为 Janna 常规、加粗。只给文字排设置字体。

## 用设计工具绘制

Figme 和 FigCraft 用户可以复制一个独立画板，保留三个独立的文本图层，分别命名 row1、row2、row3。使用 Figma 的投稿者也可以提交导出的 SVG 和 PNG。建议画板采用 4∶3，文字保留为文字，背景图与动态内容分层。请另存一份 JSON 描述各排含义。

编辑器导出的 SVG 自带 bird-template 元数据。重新导入时只读取这段配置和同名的自定文字。外部软件若移除了元数据、改变图层 ID 或把文字转成轮廓，请重新导入 JSON，对照设计稿手动配置。自由拖动的坐标、渐变、字体、蒙版和图标不会自动转换为手机布局。普通 SVG、.fig 和 .figcraft 可以作为设计参考，应用不会直接执行这些文件。可选择在 PR 中附单个作品的源稿，避免共享包含其他项目或私人照片的整份工程。

## 字段和兼容范围

- **经典圆标** 参照 [frame519.json](templates/frame519.json)。horizontal 的 0、1、2 分别为左对齐、居中、右对齐，vertical 的 0、1、2 分别为顶部、居中、底部。将 badge 设为 false 可隐藏标志。logo 默认为 15（徕卡），其他编号见 [logos.json](logos.json)。徕卡画框和徕卡经典也可设置 logo。经典圆标和指定 logo 的模板只进入新版目录。
- **001 三排** 使用 baseId -518。row1 到 row3 使用数字。0 隐藏，1 品牌标志，2 镜头参数，3 时间和地点，4 机型，5 日期时间，6 地点，7 经纬度，8 自定文字，9 哈苏字标，10 天气，11 焦距，12 光圈，13 快门，14 感光度。品牌编号见 logos.json，48 为大白鸟彩色圆标，需 1.0.6 或更高版本。选 8 时加对应的 row1Text、row2Text 或 row3Text，最多 42 个 UTF-16 单元。简版编辑器仅处理 size 为 1 的这组参数。
- **其他画框** 复制 templates 里最接近的 frame 文件。size 的 0、1、2 分别是小、中、大。只有部分画框能改主题色或行距，允许值见 index.py 的 frame_option。
- **本机布局** 保持 native 为 true。按 baseId 查 capabilities.json 对应的 mark 编号。color 为 true 才能加 accent，例如 "#FECA04"。switches 列出的字段可用布尔值覆盖，例如 mark111 可加 `"switches": {"海拔": false}`。没写的字段沿用本机设置。Lucy400 只提供选择入口。
- **1.0.2 新增本机布局**　[高亮水印](templates/mark6104.json)、[工程水印-无遮挡](templates/mark6106.json)、[自动识别车牌号](templates/mark6152.json)、[自动识别人数](templates/mark6154.json)、[自动数钢筋](templates/mark6157.json)、[奋斗水印](templates/mark6107.json) 的能力表标记为 `baseOnly`。这些模板只选用内置布局，JSON 不填写 `accent` 或 `switches`，即使空对象也应省略。请勿把识别结果、个人信息或定位数据写入模板或预览。
- **分类与用途**　模板在 [categories.json](categories.json) 的一个来源分类中登记一次，数组顺序决定目录的默认顺序。请勿使用 `also` 重复上架。[filters.json](filters.json) 只为已上架条目设置用途或显示名称。更新顺序或分类时，请递增 [index.py](index.py) 的 `CATEGORY_REVISION` 以便客户端识别旧缓存，并核对 README 中的数量和链接。
- **全新布局** 若需要新字体、任意位置、新的数据源或渲染方式，先用 Issue 附示意图和需求。需要客户端增加支持后才能发布为可用模板。

## 提交到模板库

1. Fork 本仓库并新建分支。把文件放进 templates/river-notes.json 和 previews/river-notes.png。在 categories.json 里选一个组，把 river-notes 追加到 templates 数组。文件名不含空格，ID 用英文字母或数字开头，只用字母、数字、短横和下划线，不超过 64 个字符。
2. 修改旧款时保留 ID，并提高 version。只换预览图也要提高版本。预览使用静态 PNG，不超过 1 MiB，长宽各不超过 2048，像素总数不超过 2097152。推荐 800 × 600。使用有权分享的素材，去掉个人信息和照片定位。
3. 在仓库根目录运行 `python3 index.py`，将更新的两个目录文件一并提交。不会运行脚本时可只提交源文件，在 PR 里请维护者代生成索引。
4. 发起 Pull Request。写明模板 ID、分类和变化，附浅色、深色、长地址和无定位时的效果。未验证的项目请如实标注。维护者检查后合并，用户刷新即可看到兼容更新。

请勿提交账号、密钥、真实个人数据、外部资源请求或可执行脚本。示意稿不构成时间、地点、身份或考勤真实性证明。

## 维护首页图鉴

生成索引后，在安装了 Node.js 22 和 sharp 的环境运行 `node tools/gallery.cjs`。脚本从 `catalog.json` 读取顺序和分类，更新 `gallery/` 里的轻量缩略图和 README 的图鉴区。先核对缩略图的裁切、名称和链接，再提交。点图打开的完整预览仍取自 `previews/`。请勿手改自动生成的图鉴区。

## 维护者如何对照 Figme 改稿

母版画板用「模板 ID + 两个空格 + 中点 + 两个空格 + 名称」命名，例如 `frame518  ·  001`。保存后在仓库根目录执行以下命令，路径替换为自己的文件。

```sh
python3 figme_check.py 项目.figcraft ../figme-state.json --record
python3 figme_check.py 项目.figcraft ../figme-state.json
python3 figme_check.py 项目.figcraft ../figme-state.json --draft001 ../候选001.json
```

首次对齐或已核对并发布后才用 --record。日常比较用第二条命令。它根据画板、子图层及关联组件识别变化，移动或重命名也可能触发提示。指纹留在本机，不随作品提交。

第三条命令用于当前项目的 001 实例。它只转换三排显示开关和已支持的品牌标志，差异写入新的候选文件。它不会把示例地址和拍摄参数写成常量。品牌编号见 logos.json。其他画板的改动请根据 capabilities.json 或 frame_option 手动映射。核对预览与配置后再发布，保存设计稿不会自动推送。

本地核对索引、预览摘要与版本时，先运行 `python3 index.py`，再运行 `python3 verify.py origin/main`。仅校验当前文件可省略 origin/main。校验通过后仍需检查预览是否反映真实布局。

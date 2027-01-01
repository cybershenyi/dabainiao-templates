# 大白鸟水印相机 · 水印模板库

[新手教程与投稿规则](CONTRIBUTING.md) · [001 离线编辑器 Beta 1](editor.html) · [示例 JSON](examples/my-first-frame.json)

在应用中打开「在线模板」，选择分类并下载。旧版可将 GitHub 来源设为 `cybershenyi/dabainiao-templates`。

## 1.0.9 · 角标间距与阴影优化

- **角标间距** 调整某日系列安卓默认角标的防伪码位置，缩小与上一行的间距，给照片底边留出更多空间。
- **末字阴影** 阴影跟随整行文字缩放，浅色背景下最后一个字符也能看清。
- **倒置拍照** 修复手机倒置竖拍时部分角标和电网表格的位置偏差，拍后修改水印也能保留原位置。

以上调整由 1.0.9 客户端提供，已下载的模板无需重新下载。

## 1.0.8 · 角标与片号优化

- **电网水印** 表格默认贴近照片右下角，不额外叠加角标。
- **某道角标** 调整 9 款本机模板的弧形角标大小和字距，切换系列时按新模板匹配角标。
- **Lucy400 片号** 编辑已拍照片时，切换其他样式再切回来，保留这张照片的原片号。

## 1.0.5 · 水印来源与排序校正

- **来源去重**　「03 工程水印」、电网水印和电子时钟水印只在某日显示，元道水印只在某道显示。某日 33 款的顺序保持不变。
- **默认排序**　某讯收录 15 款，某道收录 10 款。工程记录等 6 款归入某讯，市政环卫归入某道。
- **已下载模板**　相机、在线目录和已下载列表同步使用新版默认分类，保留手动移动的分类与置顶设置。右下角角标跟随模板原始来源。

## 1.0.4 · 水印重绘与连续修改

- **本机原片**　匹配到拍摄时保留的可编辑原片后，可在本机恢复水印并继续编辑，免上传、免 AI 费用。修改过文件或缺失原片时可使用 AI 修复。
- **导入照片**　优化[纯时间水印](templates/mark18.json)、[纯日期水印](templates/mark26.json)和[电网水印](templates/mark6144.json)的识别与排版。根据可辨认的角标轮廓匹配位置和大小。AI 补全的遮挡区域可能与实景不同。
- **继续修改**　在单张水印的 AI 修改预览中，可以保留已勾选项，再补充新要求。同一项以最后一次修改为准。

以上功能由 1.0.4 客户端提供，已下载的模板可以继续使用。

## 1.0.2 · 通用水印与在线目录同步

- **某日通用系列**　按相机默认顺序收录 33 款。第 02 款「考勤打卡」默认显示天气，第 07 款默认不显示天气。
- **六款新增入口**　高亮水印、工程水印-无遮挡、自动识别车牌号、自动识别人数、自动数钢筋和奋斗水印需要 1.0.2 及以上版本。它们调用应用内置布局，模板文件仅选择样式。识别功能由客户端提供，下载模板不会安装识别模型。
- **右下角角标**　1.0.2 会按本机布局的来源搭配角标。某日、某克、某道各用本系列样式，没有专属款时使用白鸟通用角标。移动分类不影响配对。
- **现有设置**　本机布局沿用设备上的编辑内容和开关。预览中的文字卡展示主要字段，实际样式、可用字段和识别状态以应用为准。置顶、已下载和待更新状态可能改变列表中的显示顺序。

[完整目录](catalog.json) 共 92 款，包含 72 款本机布局、19 款画框和 Lucy400。[旧版兼容目录](index.json) 保留 18 款画框。每款模板只归入一个来源分类。历史预设保留原文件路径，已停用的条目不再列入推荐目录。

| 分类 | 款数 | 模板配置 |
| --- | ---: | --- |
| 某米 | 8 | [经典参数](templates/frame501.json)、[胶片底栏](templates/frame502.json)、[徕卡画框](templates/frame503.json)、[胶片黑框](templates/frame504.json)、[徕卡经典](templates/frame505.json)、[新年相纸](templates/frame506.json)、[新年叠字](templates/frame507.json)、[经典圆标](templates/frame519.json) |
| 黑厂 | 5 | [001](templates/frame518.json)、[双反底栏](templates/frame514.json)、[双反白框](templates/frame515.json)、[哈苏叠字](templates/frame516.json)、[哈苏橙点](templates/frame517.json) |
| 胶片 | 2 | [LCD 胶片日期](templates/frame513.json)、[Lucy400](templates/lucy400.json) |
| 某讯 | 15 | [经典时间地点](templates/frame508.json)、[经典时间地点](templates/mark29.json)、[电子时钟](templates/frame509.json)、[铭记这一刻](templates/mark0.json)、[考勤打卡](templates/mark1.json)、[工程记录](templates/frame510.json)、[工程记录](templates/mark2.json)、[物业管理](templates/mark3.json)、[执勤水印](templates/mark4.json)、[会议记录](templates/mark5.json)、[品牌宣传](templates/mark6.json)、[现场拍照](templates/frame511.json)、[现场拍照](templates/mark7.json)、[经纬度水印](templates/mark109.json)、[纪念日水印](templates/mark39.json) |
| 某道 | 10 | [现场拍照](templates/mark52.json)、[元道水印](templates/mark106.json)、[疫情防控](templates/mark47.json)、[考勤打卡](templates/mark46.json)、[通用水印](templates/mark45.json)、[工程水印](templates/mark105.json)、[工程记录](templates/mark31.json)、[消防用具](templates/mark48.json)、[市政环卫](templates/mark32.json)、[经纬天气](templates/frame512.json) |
| 某日 | 33 | [时间地点天气](templates/mark111.json)、[考勤打卡](templates/mark118.json)、[工程水印](templates/mark9.json)、[自定义水印](templates/mark28.json)、[执勤水印](templates/mark14.json)、[秒表水印](templates/mark6127.json)、[考勤打卡](templates/mark202.json)、[工作记录](templates/mark200.json)、[高亮水印](templates/mark6104.json)、[工程水印-无遮挡](templates/mark6106.json)、[物业水印](templates/mark43.json)、[自动识别车牌号](templates/mark6152.json)、[自动识别人数](templates/mark6154.json)、[环卫水印](templates/mark44.json)、[自动数钢筋](templates/mark6157.json)、[大时刻水印](templates/mark17.json)、[元道经纬水印](templates/mark6135.json)、[纯时间水印](templates/mark18.json)、[品牌水印](templates/mark6146.json)、[小时刻水印](templates/mark19.json)、[自定义标题](templates/mark6114.json)、[奋斗水印](templates/mark6107.json)、[网格化管理](templates/mark6151.json)、[电网水印](templates/mark6144.json)、[电子时钟水印](templates/mark6147.json)、[纯日期水印](templates/mark26.json)、[日期地点水印](templates/mark20.json)、[每日心情水印](templates/mark6126.json)、[日历水印](templates/mark6136.json)、[宝宝年龄水印](templates/mark6105.json)、[宝宝出生天数](templates/mark6112.json)、[宝宝成长记录](templates/mark6129.json)、[宝宝日记水印](templates/mark6140.json) |
| 某克 | 8 | [考勤打卡](templates/mark51.json)、[物业快捷输入水印](templates/mark103.json)、[工程水印](templates/mark110.json)、[红色图钉水印](templates/mark27.json)、[国家电网水印](templates/mark11.json)、[考勤打卡（地图）](templates/mark104.json)、[时间地点天气](templates/mark53.json)、[日常水印](templates/mark113.json) |
| 其他 | 11 | [会议记录2](templates/mark10.json)、[旅行水印](templates/mark33.json)、[宝宝成长水印](templates/mark34.json)、[文档注释](templates/mark35.json)、[美食日记](templates/mark36.json)、[心情水印](templates/mark37.json)、[可爱天气水印](templates/mark38.json)、[生日水印](templates/mark40.json)、[不合格水印](templates/mark49.json)、[自定义水印](templates/mark107.json)、[工程记录](templates/mark115.json) |

## 原创水印

仅收录作者确认的原创作品，目前暂无。

| 水印名称 | 预览 | 模板配置 | 版本 |
| --- | --- | --- | --- |

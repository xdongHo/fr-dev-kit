---
keywords: [决策报表, frm, 报表块, Tab块, 图表块, 绝对画布块, body布局, 自适应布局, 组件联动, showCardByIndex, gotoPage, 报表块翻页, 参数界面自动查询, 组件隐藏, 跑马灯, 定时刷新, 大屏背景canvas, 新旧决策报表]
---
<!--
KB_INDEX: {
  "title": "决策报表 FRM 组件与 JS 交互（官方帮助文档融合）",
  "stage": "knowledge",
  "tags": ["FR11", "决策报表", "frm", "官方文档沉淀"],
  "keywords": ["决策报表简介设计界面", "body布局自适应固定绝对", "报表块属性内容显示方式", "Tab块属性showCardByIndex", "图表块", "绝对画布块", "组件属性样式跟随主题", "组件复用组件库", "参数界面自动查询parameterCommit", "报表块gotoPage翻页", "Tab轮播切换联动", "组件隐藏setVisible", "决策报表跑马灯", "定时刷新location.reload", "大屏canvas背景", "新旧决策报表转换", "超级链接当前决策报表对象", "控件点击后查询"],
  "summary": "FR 决策报表（frm）组件体系与 JS 交互配方：frm 结构与布局方式（自适应非固定/固定/绝对）、报表块/Tab块/图表块/绝对画布块属性、组件样式与复用、参数界面与 body 控件查询、Tab 块 JS（轮播/联动/隐藏/同步）、报表块翻页与跑马灯、组件联动与隐藏、定时刷新、大屏 canvas 背景族、新旧版本转换。融合 ares_wiki 官方帮助文档 106 页。",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 3 处）"
  }
-->

# 决策报表 FRM 组件与 JS 交互

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 3 处）

> 融合 FineReport 11.0 官方帮助文档「决策报表应用」106 页。与 comm 仓 `ckzl/lc/07_FRM决策报表.md`、`ckzl/lc/09_附录A_决策报表构建.md`（Java 构建）互补。

## 1. frm 结构

- **参数界面**（North）：控件+查询按钮；参数界面设置项与 cpt 参数面板类似
- **body**（Center）：组件容器；组件=报表块/图表块/Tab块/绝对画布块/控件（图片控件等）
- 组件树：Form > ParameterPane + WFitLayout(body) > BoundsWidget > 各组件（comm 仓 `报表平台BOM拆解.md` 有 BOM 对照）

## 2. 布局方式（决策报表布局方式）

| 布局 | 特点 | 适用 |
|---|---|---|
| 自适应 > 非固定布局 | 组件按比例随容器伸缩 | 大屏/响应式主流 |
| 自适应 > 固定布局 | 组件尺寸固定 | 固定分辨率 |
| 绝对布局 | 组件自由绝对定位，**支持组件重叠**（图层式） | 精细大屏设计 |

- 自适应属性：整体自适应属性（拉伸/缩放策略）、报表块内容显示方式（表格内容自适应/滚动条）
- 布局切换：非固定↔固定↔绝对可互转（组件位置映射）
- ⚠ 新旧决策报表：新版自适应引擎；旧版模板「转换至新版」后属性重新配置；`this.content.setMinSize is not a function` 等报错多为新旧混用插件
- Chrome 最小字号限制：<最小字号显示不一致（设计时避免过小字号）
- 开发者调试：`op=editable_preview` 直接浏览器内拖拽调整组件位置/大小/层级（URL 访问开发者调试）

## 3. 组件体系

### 3.1 报表块（report0...）

- 基本属性：组件名/可见/背景/边框；**内容显示方式**：表格内容自适应（缩放）vs 滚动条
- 报表块工具栏可配；报表块并行计算（性能选项）
- 编辑界面=简化 cpt（无参数面板，数据集共享模板）
- 报表块分页与冻结：报表块内支持分页（gotoPage 接口翻页）+ 重复标题行/冻结
- 报表块分栏：同 cpt 分栏
- ⚠ 报表块与普通报表区别：无参数面板/无模板 Web 属性/事件在组件上

### 3.2 Tab 块（tabpane0...）
> ⚠ FR10：_g() 在 FR10 中方法较少（主要是填报场景）；FR11 扩展为主要全局接口【版本速查表 JS 类】

- Tab 属性：整体（布局/背景）+ Tab 页标题面板（样式：默认/上菜单/下菜单/滑动式）+ 每个 Tab 页（内容可放组件）
- JS 核心接口：`_g().getWidgetByName("tabpane0").showCardByIndex(n)` / `getShowIndex()` / `setTabVisible(bool)` / `setTitleVisible(bool)`

### 3.3 图表块 / 绝对画布块 / 其他

- 图表块：直接拖图表组件；移动端内边距导致图不一致（内边距配置）
- 绝对画布块：块内自由摆图表（大屏精细布局）；复制绝对画布块报"超出边界"= 坐标超块尺寸
- 图片控件（上传图片+超链）、点九图填充（边框图片拉伸）、日历组件、数字时钟/滚动消息/视频播放/HikVision 视频流（插件控件）

### 3.4 组件属性与复用

- 组件名称唯一；坐标尺寸；样式：**跟随主题**（FR11 主题系统）或自定义
- 组件排版对齐/自动间距（自适应布局下）
- 组件复用：Mini 组件商城/在线组件库/本地组件（保存组件 → 其他模板引用；组件版本管理）

## 4. 参数界面与查询
> ⚠ FR10：单元格富文本（同格多样式）为 FR11 新增，FR10 单元格样式单一【版本速查表 样式 类】
> ⚠ FR10：getParameterContainer() 参数容器接口为 FR11 11.0+ 新增，FR10 用 this.options.form 或 widget 对象层级获取【版本速查表 参数 类】

```javascript
// 参数界面自动查询（初始化后/编辑结束事件）
_g().parameterCommit();

// body 控件点击后才查询（body 控件改参数即触发组件刷新——需要"点查询才查"时）
// 方案：body 控件编辑后事件不直接赋参，点击按钮时统一取值传参：
var a = _g().getWidgetByName('a').getValue();
// 通过 _g().getWidgetByName('report0').gotoPage(1, {p: a}, true) 带参刷新

// 参数面板取 body 控件值（互相取值）
_g().getWidgetByName("area").getValue();                       // body 控件
_g().getParameterContainer().getWidgetByName('text').getValue(); // 面板控件
```

- 参数组合前进/后退：JS 维护二维数组历史栈逐组赋值提交
- 查询不同时间周期（近 7 天按钮）：`${=date(...)}` / `new Date()` 计算赋值日期控件
- 控件联动并查询：body 下拉框编辑后联动另一控件字典（`setValue`+sql 过滤）
- ⚠ value 函数在决策报表中无联动效果；单元格富文本无联动

## 5. 组件联动

- **超级链接-当前决策报表对象**：frm 专有超链类型，report0 点击传参刷新 report1/chart（组件间联动标准做法）
- 控件和报表块联动：JS `gotoPage(pn, para, noCache)` 带参刷新报表块 / 图表块 changeParameter
- 报表块类 Tab 联动：超链显隐报表块模拟 Tab
- 报表块内容折叠展开：行高条件属性+传参
- 报表块数据变化后联动图表块（图表数据源=报表块单元格）：加刷新 JS 联动

## 6. Tab 块 JS 配方

| 场景 | 配方 |
|---|---|
| Tab 轮播 | setInterval 调 `showCardByIndex((i+1)%n)` |
| 切换 Tab 联动报表块 | Tab 切换事件里给报表块传参/过滤 |
| 多 TAB 同步切换 | 多个 Tab 块在各自切换事件里同步 showCardByIndex |
| 查询后停留在当前 Tab | Tab 切换事件记录 `FR.IndexNum`，查询后初始化事件恢复 |
| 点击超链切 Tab | 超链 JS `showCardByIndex(0/1/2)` |
| 隐藏 Tab 页 | `setTabVisible(false)` 或 setTimeout 初始化隐藏；数据库字段控制：SQL 查标记 → JS 显隐 |

## 7. 报表块 JS 配方
> ⚠ FR10：报表分页接口 getCurrentPageIndex/getReportTotalPage 为 FR11 新增，FR10 无【版本速查表 JS 类】

```javascript
var re = _g().getWidgetByName("report0");
re.gotoPage(pn, "{month:5}", true);        // 带参跳页（noCache）
re.getCurrentPageIndex() / re.getReportTotalPage();
re.setVisible(false);                      // 隐藏组件（配合自定义切换查看）
re.startMarquee() / re.stopMarquee();      // 报表块跑马灯（冻结后滚动）

// 报表块定时翻页：setInterval gotoNextPage 到尾回首页
// 自定义切换查看：按钮组事件逐个 setVisible(true/false)
// 报表块滚动：setScrollTop / scrollTo（comm 仓 10_前端滚动与焦点恢复 有系统配方）
```

## 8. 刷新与轮播

```javascript
// 决策报表定时刷新（大屏）
setInterval('location.reload();', 10000);
var timer = setInterval('location.reload();', 10000);   // 存句柄可 clearInterval
// 报表块级刷新插件：定期刷新/监控刷新（不整页刷）
// 多张报表轮播：URL 定时跳转 + 鼠标移入暂停（time() 计时器）
// 点击跳转/定时跳转：window.location = encodeURI(encodeURI("${servletURL}?viewlet=xx"))
```

⚠ tab 轮播久了卡住：轮播回调里 DOM 泄漏（interval 嵌套）——clearInterval 管理句柄。

## 9. 大屏背景特效（canvas 族）

`$("body").prepend('<canvas id="canvas" style="position:absolute;...">')` + 初始化后事件绘制：动态波浪/旋转星空/旋转网格/抽象动画（引用 CSS）/粒子上浮/粒子漩涡/粒子穿梭——canvas 动画脚本（各 40-140 行），通用骨架：

1. body 前 prepend 全屏 canvas（zIndex 低于组件）
2. 动画函数 requestAnimationFrame/setInterval 绘制
3. 组件背景设透明露出特效

## 10. FAQ 速查

| 问题 | 处理 |
|---|---|
| 复制绝对画布块报超出边界 | 目标块尺寸小于源内容坐标——先扩块再粘 |
| frm 按钮筛选数据迟钝 | body 控件即改即查压力大——改"点查询才查"模式 |
| 背景图片上传后格式大小变化 | 平台压缩——外置图片背景插件/大图分离 |
| 预览不显示 body 图片背景 | 背景图片路径/权限；自适应缩放裁剪 |
| tab 轮播久了卡住 | interval 句柄管理（§8） |
| 移动端横向布局 report 内容不滚 | 横向布局插件限制 |
| 安卓电视全屏自适应错误 | 自适应引擎版本/分辨率档位 |
| setMinSize 报错 | 新旧 frm/插件混用——统一新版 |
| 字号与设计不一致 | Chrome 最小字号限制 |

## 来源

- ares_wiki/sources/finereport-helpdoc/pages/决策报表应用/决策报表简介 / 第一张决策报表 / 决策报表学习路径 / 决策报表新旧版本说明 / 开发者调试 / 决策报表body / 决策报表布局方式 / 决策报表自适应属性 / 决策报表自适应常见问题 / 决策报表常见问题
- ares_wiki/sources/finereport-helpdoc/pages/决策报表应用/组件/（报表块、Tab块、图表块、绝对画布块、组件属性、组件操作、组件复用、组件排版对齐、决策报表数据源、决策报表设置报表块分栏/分页与冻结）
- ares_wiki/sources/finereport-helpdoc/pages/决策报表应用/参数与查询/（参数界面、决策报表自动查询、决策报表实现控件联动并查询、决策报表控件实现点击查询按钮后才能查询、JS实现决策报表参数界面自动查询、JS实现参数组合筛选的前进和后退、JS实现在报表参数界面获取body中控件的值、JS获取决策报表参数界面控件值、查询不同时间周期的数据、JS实现控件和报表块联动）
- ares_wiki/sources/finereport-helpdoc/pages/决策报表应用/JS交互/（决策报表JS使用索引、Tab 块族 7 篇、报表块族：定时翻页/自定义切换/自定义按钮翻页/隐藏组件/滚屏跑马灯/点击标题排序、定时刷新、报表块数据变化后刷新联动图表块、暂停和继续轮播、点击跳转和定时跳转、动态背景边框、网页框刷新、实时时间、大屏 canvas 背景族 7 篇）
- ares_wiki/sources/finereport-helpdoc/pages/决策报表应用/联动与展开/（决策报表组件联动、超级链接-当前决策报表对象、超链实现报表块类Tab联动、报表块内容折叠和展开、决策报表实现动态折叠树、动态展示区域地图、单元格以HTML展示）
- ares_wiki/sources/finereport-helpdoc/pages/决策报表应用/移动端样式/（TAB标签面板样式、单选复选按钮组移动端样式、控件移动端样式、日期控件移动端样式、简约下拉样式）+ 插件控件（图片控件、数字时钟、滚动消息、视频播放、HikVision、手写签名、横向布局、外置图片背景、组件事件管理、只支持中文搜索下拉框、网页框控件）

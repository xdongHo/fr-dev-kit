---
keywords: [普通报表JS, highlightRow, highlightCol, highlightCell, highlightCross, showTooltip, setCellFont, 行高列宽JS, 跑马灯, 定时刷新, 实时时间, 工具栏JS, 冻结居中黑框, 数据分析居中, 单元格合并, 分页取值]
---
<!--
KB_INDEX: {
  "title": "普通报表 JS 示例集（官方帮助文档融合）",
  "stage": "knowledge",
  "tags": ["FR11", "JS", "普通报表", "官方文档沉淀"],
  "keywords": ["addEffect单元格特效族", "highlightRow行变色", "highlightCol列变色", "highlightCell单元格变色", "highlightCross行列变色", "setCellFont行字体", "showTooltip提示换行图片", "单元格合并相同值", "setRowHeight setColWidth", "getRowCount", "startMarquee跑马灯", "定时刷新setInterval", "实时时间", "工具栏toolBarFloat", "工具栏按钮setEnable", "冻结居中黑框", "centerReport", "隐藏滚动条", "分页预览取单元格值"],
  "summary": "普通报表（cpt 分页/数据分析）JS 示例集：addEffect 单元格特效族（行/列/格/十字变色+字体+提示）、单元格值与行高列宽接口、跑马灯滚屏、定时刷新与实时时间、工具栏 JS（位置/样式/按钮控制/隐藏）、冻结居中黑框/数据分析黑边框等前端修复。融合 ares_wiki 官方帮助文档 46 页。",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 5 处）"
  }
-->

# 普通报表 JS 示例集

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 5 处）

> 融合 FineReport 11.0 官方帮助文档「报表应用/普通报表JS示例」46 页。接口签名详见本文档集 `JS-API接口速查.md`。

## 1. 单元格特效（addEffect 族）
> ⚠ FR10：_g() 在 FR10 中方法较少（主要是填报场景）；FR11 扩展为主要全局接口【版本速查表 JS 类】

```javascript
// 悬浮/点击 行变色（离开恢复 / 再次点击恢复：toggle:true）
_g().addEffect('highlightRow', {color: '#fce4ec'});
_g().addEffect('highlightRow', {color: '#fce4ec', toggle: true});

// 列变色 / 单元格变色 / 行列十字变色
_g().addEffect('highlightCol', {color: '#e3f2fd'});
_g().addEffect('highlightCell', {color: '#fff3e0'});
_g().addEffect('highlightCross', {color: '#e8f5e9'});

// 点击/悬浮 字体变化（格/行）
_g().addEffect('setCellFont', {cell: [1,1], color: 'red', bold: true});
_g().addEffect('setRowFont', {row: 1, color: 'blue'});

// 悬浮提示（文字/图片）
_g().addEffect('showTooltip', {cell: [0,1], text: '提示文字'});
_g().getColumn(1).showToolTip({text: '...', style: {...}});
```

要点：事件加在报表加载结束；冻结报表上特效位置对齐注意；多行一组变色用扩展行分组计算（48 行级 JS）。

## 2. 提示与显示

```javascript
// 单元格提示换行（内容提示 title 支持 \n）
$("td[id^=B1-]").attr("title", "月底在职的销售员\n含月底当天离职");

// 修改内容提示框字体样式（重定义 title 弹层 CSS，setTimeout 包裹）

// 相同内容合并（扩展后同值合并，数据分析/分页前端态）
$(".x-table tr:first td").each(function() { /* 同值相邻合并 rowspan 逻辑 */ });
```

## 3. 单元格值与结构接口
> ⚠ FR10：三级表格对象（Cell/Row/Column）为 FR11 11.0.7+ 新增，FR10 无此 API【版本速查表 JS 类】
> ⚠ FR10：FR10 中 getCellValue/setCellValue 仅填报预览可用；FR11 扩展到所有预览类型【版本速查表 JS 类】

```javascript
// 分页预览取值/赋值
var a = _g().getCell(1,1).getValue();
_g().setCellValue(1,1,"订单号");           // 行列号从 0

// 行高列宽
_g().setRowHeight(3, 35);  _g().getRow(3).getHeight();
_g().setColWidth(3, 60);   _g().getColumn(3).getWidth();
// 鼠标所在行行高变化：$('tr').each(...) hover 加高

// 行列总数
var rows = _g().getRowCount(); var cols = _g().getColumnCount();

// 单元格背景圆角
_g().setRadius(35, {...});
```

## 4. 跑马灯与滚屏

```javascript
// 冻结标题行后自动滚屏
_g().startMarquee();                        // 默认配置
_g().startMarquee({stopOnHover: true, interval: 300, step: 2});   // 悬停暂停/速度
_g().stopMarquee();
// 首尾相接跑马灯：HTML 显示内容 + JS 克隆首行拼接（决策报表同款 JS）
```

## 5. 刷新与实时

```javascript
// 定时刷新（每 10 秒）
setInterval("self.location.reload();", 10000);
// 定点刷新：加载结束事件里计算距下一整点的时间差再 setTimeout

// 实时时间（秒级更新）
function appendzero(obj){ return obj < 10 ? "0" + obj : obj; }
setInterval(function() {
    var d = new Date();
    // 拼字符串赋给单元格（innerHTML）
}, 1000);

// 时钟效果：canvas 绘制（104 行级 JS）
```

## 6. 工具栏 JS

```javascript
// 工具栏位置/样式
_g().getToolbar().toolBarFloat('left|center|right');
_g().getToolbar().setStyle({height: 40, ...});

// 按钮控制（email/export 等内置按钮按 widget 名取）
_g().getToolbar().getWidgetByName("email").setEnable(false);
_g().getToolbar().setVisible(false);           // 隐藏工具栏（或模板 Web 属性取消"使用工具栏"）

// 自定义工具栏按钮控制参数栏显隐
$('.parameter-container').css('visibility', 'hidden');   // visible 恢复

// 工具栏计数按钮：getCellValue("A1") 计数展示；分页跳转按钮：$('.x-toolbar input').val() 取页码 _g().gotoPage(n)
// 修改邮件格式：$('#fr-btn-Email').click(...) 拦截改参
```

## 7. 预览修复配方

| 问题 | 配方 |
|---|---|
| 冻结+居中显示出现黑框 | 报表显示位置改左上，或加载结束 JS `$('.reportPane')` 调宽度对齐（12 行级） |
| 数据分析预览居中 | `_g().centerReport()` |
| 数据分析选中单元格黑边框 | `_g().curLGP.hideSelectFrame()`；或 `.fDright` class 移除/改色 |
| 隐藏滚动条 | 接口 `setHScrollBarVisible/setVScrollBarVisible`（需插件支持旧版本） |
| 隐藏工具栏 | §6 setVisible(false) |

## 8. 刷新方法总结（刷新报表页面的方法）
> ⚠ FR10：FR11 已废弃 contentPane（可用但不推荐），统一改用 _g() 接口；FR10 仍以 contentPane 为主要方式【版本速查表 JS 类】

| 方法 | 场景 |
|---|---|
| `location.reload()` | 整页刷新（丢未提交态） |
| `_g().parameterCommit()` | 带参数重新查询（保留控件值） |
| `FR.Chart.WebUtils.getChart("A1").refreshChart()` | 只刷图表 |
| `contentPane.loadContentPane()` | 重载报表内容（不整页） |
| 定点刷新 | 加载结束计算距目标时间差 setTimeout |
| setInterval 定时 | 监控类页面（10 秒例） |

## 9. 坑点

1. addEffect 系列 11.0+ 官方推荐，替代旧版 `contentPane`+jQuery 手写 hover（性能更好且冻结/分页兼容）
2. 特效/接口调用时机：加载结束事件 + setTimeout 兜底
3. 定时刷新整页 `location.reload()` 会丢未提交状态——填报页禁用；图表级刷新用 `refreshChart`
4. 分页预览取单元格值只能取**当前页**渲染单元格
5. `$('.x-table')` 类 DOM 方案受前端版本影响（新前端样式/新计算引擎结构变化）——优先官方 addEffect/接口
6. 工具栏按钮 widget 名：内置按钮有固定名（email/export 等），自定义按钮自命名——JS 控制前先确认名
7. 跑马灯配冻结标题行使用；无标题行版本注意滚到底部循环逻辑

## 来源

- ares_wiki/sources/finereport-helpdoc/pages/报表应用/普通报表JS示例/单元格背景JS示例索引 + 背景族（highlightRow-4914、highlightCol、highlightCell、highlightCross、多行变色、字体变化）
- ares_wiki/sources/finereport-helpdoc/pages/报表应用/普通报表JS示例/单元格显示内容JS示例索引 + 内容族（提示换行、提示框字体、内容合并、悬停图片/文字、时钟、可旋转图片弹框）
- ares_wiki/sources/finereport-helpdoc/pages/报表应用/普通报表JS示例/分页与结构/（获取分页预览单元格的值、改变指定行行高列宽、鼠标所在行行高、获取行高列宽、获取行列总数、单元格圆角）
- ares_wiki/sources/finereport-helpdoc/pages/报表应用/普通报表JS示例/跑马灯/（跑马灯简介、自动滚屏跑马灯、首尾相接跑马灯）
- ares_wiki/sources/finereport-helpdoc/pages/报表应用/普通报表JS示例/定时刷新族/（普通报表定时刷新、显示实时时间、刷新报表页面的方法总结）
- ares_wiki/sources/finereport-helpdoc/pages/报表应用/普通报表JS示例/工具栏/（工具栏JS示例、位置、高度、按钮属性、隐藏工具栏、计数、跳转指定页、参数栏显隐、邮件格式）
- ares_wiki/sources/finereport-helpdoc/pages/报表应用/普通报表JS示例/预览修复/（冻结标题居中黑框、数据分析居中、数据分析黑边框、隐藏滚动条）

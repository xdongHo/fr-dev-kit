---
keywords: [JS API, _g(), FR对象, FS, duchamp, contentPane废弃, 全局接口, 控件接口, 表格接口, addEffect, getCellValue, setCellValue, 工具栏接口, 分页接口, 导出接口, 填报预览专有, 图表对象接口, 跑马灯, FVS接口]
---
<!--
KB_INDEX: {
  "title": "JS-API 接口速查（官方帮助文档融合）",
  "stage": "knowledge",
  "tags": ["FR11", "JS API", "官方文档沉淀"],
  "keywords": ["_g()全局对象", "FR.servletURL", "FR.Msg", "FR.ajax", "FS.tabPane", "duchamp FVS", "contentPane废弃", "getParameterContainer", "控件通用接口getValue setValue", "表格对象接口getCell addEffect", "highlightRow showTooltip", "setCellFont setRowHeight", "工具栏getToolbar", "分页gotoPage", "导出exportReportToExcel", "填报专有writeReport appendReportRow", "图表getChart getChartWithIndex", "跑马灯startMarquee", "JSAPI兼容说明"],
  "summary": "FR JS API 全接口签名级速查：使用方式（模板内/Web页面）与 11.0 兼容说明（contentPane 废弃/新前端/新计算引擎）、全局接口（_g/FR/FS/duchamp）、控件通用+专有接口、表格对象与 addEffect 特效族、工具栏/分页/导出/填报专有/图表对象接口、FVS 页面组件接口、移动端专有。融合 ares_wiki 官方帮助文档 73 页 JS API 目录。",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 13 处）"
  }
-->

# JS-API 接口速查

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 13 处）

> 融合 FineReport 11.0 官方帮助文档「二次开发/JS API」73 页。条目级摘要见 `ckzl/lc/fr11_knowledge/js-api二次开发/`；comm 前端接口文档另见 `前端接口文档/`。

## 1. 使用方式

```javascript
// 模板内（控件事件/面板事件/Web属性事件）直接用
_g().getParameterContainer().getWidgetByName("comboBox0").setValue("华东");

// Web 页面（iframe 嵌报表）：引入 finereport.js 后跨 iframe 调用
<script type="text/javascript" src="/webroot/decision/view/report?op=fr_js&resource=finereport.js"></script>
document.getElementById('reportFrame').contentWindow._g().writeReport();
```

## 2. 11.0 兼容要点（升级必读）

1. **contentPane 对象废弃**（10.0 → 11.0）：改用 `_g()`；`contentPane.getWidgetByCell` → `_g().getWidgetByCell`
2. **新决策报表（新版 frm）**：部分旧接口不可用；跨组件用 `_g().getWidgetByName('组件名')`
3. **新计算引擎**：部分前端 DOM 结构变化，`$('.x-table')` 类选择器注意
4. 高版本接口低版本环境报错——用前查版本；`FR.remoteEvaluate` 受脚本调用公式限制管控
5. 非官方接口（内部 class）不保证兼容

## 3. 全局接口

### 3.1 _g()（报表全局对象）
> ⚠ FR10：getPreviewType 接口为 FR11 新增；FR10 无【版本速查表 JS 类】

```javascript
_g()                                        // 报表全局对象
_g().getParameterContainer()                // 参数面板容器（getWidgetByName/collapse/expand/submit）
_g().parameterCommit()                      // 触发参数查询
_g().loadContentPane()                      // 重载内容
_g().getPreviewType()                       // 预览方式（分页/填报/数据分析）
_g().getWidgetByCell("A1")                  // 填报单元格控件
_g().getWidgetsByName("name")               // 扩展控件数组
_g().getCellValue("A1") / setCellValue(...) // 单元格值
_g().verifyReport() / writeReport()         // 填报校验/提交
```

### 3.2 FR 对象

```javascript
FR.servletURL            // /webroot/decision/view/report
FR.serverURL             // http://ip:port
FR.Msg.alert/confirm/prompt/toast            // 消息框
FR.showDialog(title,w,h,content,option)      // 对话框；FR.closeDialog()
FR.ajax({url, data, success})                // 异步请求（FVS 用 duchamp.ajax）
FR.doHyperlinkByGet / doHyperlinkByPost      // 超链跳转（POST 可带大数据）
FR.doURLPrint(printurl, config)              // 打印
FR.remoteEvaluate('=公式')                    // 执行 FR 公式（受安全限制）
FR.Chart.WebUtils.getChart("A1")             // 图表对象（见图表接口）
FR.columnRow2CellStr({col,row})              // 行列号→单元格字符串
FR.location                                  // 移动端定位
```

### 3.3 FS 对象（决策平台内）

```javascript
FS.tabPane.addItem({title:"xx", src:"url"})  // 平台新标签页打开
FS.tabPane.closeActiveTab()                  // 关当前标签
FS.signOut()                                 // 登出
```

### 3.4 duchamp 对象（FVS）

```javascript
duchamp.getWidgetByName("组件名")             // FVS 组件
duchamp.reload() / duchamp.refresh(...)      // 页面刷新
duchamp.exportTemplate({format:"pdf",merge:true})  // FVS 导出
duchamp.requestFullscreen() / exitFullscreen()
duchamp.ajax({...})                          // FVS 内请求
duchamp.getWidgetByName("Tab1").showCardByIndex(2)
duchamp.pauseRollPlay() / continueRollPlay() // 轮播控制
duchamp.linkageGlobal(...)                   // 全局参数联动
```

## 4. 控件接口

### 4.1 通用
> ⚠ FR10：Excel/Word 导出水印为 FR11 11.0.9+ 新增，FR10 仅 PDF 模板水印【版本速查表 导出 类】
> ⚠ FR10：控件 getType()/setWaterMark()/setPopupStyle() 接口为 FR11 11.0+ 新增，FR10 无【版本速查表 参数 类】

```javascript
w.getValue() / w.getText()      // 值/显示文本
w.setValue(v)                   // 赋值（多选控件数组/约定分隔串）
w.setVisible(bool) / w.isVisible()
w.setEnable(bool) / w.isEnabled()
w.reset()                       // 重置为默认值
w.getType()                     // 控件类型
w.setWaterMark("提示")           // 水印
w.fireEvent("事件名")            // 手动触发事件
```

获取控件三途径：事件内 `this`；面板 `this.options.form.getWidgetByName(name)`（旧）；`_g().getParameterContainer().getWidgetByName(name)`（新推荐）。

### 4.2 专有
> ⚠ FR10：复选按钮 setCellsQuick/setCellsValueInBatch 批量接口为 FR11 11.0.6+ 新增，FR10 无【版本速查表 参数 类】

| 控件 | 接口 |
|---|---|
| 下拉框 | `setName4Empty("空值显示")` |
| 复选按钮 | `setCellsQuick / setCellsValueInBatch`（批量赋值） |
| 按钮 | `doClick()` |
| 日期 | `setMaxAndMinDate(start,end)` / `setPopupStyle(...)` |

## 5. 表格接口（报表块/FVS 表格/单元格特效）

### 5.1 表格对象
> ⚠ FR10：隐藏滚动条接口 FR10 需 10.0.19+；FR11 全系支持【版本速查表 JS 类】
> ⚠ FR10：三级表格对象（Cell/Row/Column）为 FR11 11.0.7+ 新增，FR10 无此 API【版本速查表 JS 类】

```javascript
var report = _g().getWidgetByName('report0');   // 报表块
report.getCell(1,1)                             // 单元格对象（行列 1 起）
report.getRow(i) / getColumn(j)                 // 行/列对象（setHeight/setWidth/setStyle/showToolTip）
report.getRowCount() / getColumnCount()
report.onMouseClick(...)                        // 事件绑定
report.scrollTo(x,y) / getScrollOffset()
report.setRadius(...)                           // 圆角
report.startMarquee() / stopMarquee()           // 跑马灯滚动
report.setHScrollBarVisible(false)              // 隐藏滚动条
```

单元格对象：`getPosition/getRow/getColumn/getValue/setValue/showToolTip/setStyle({...})`；工具函数 `cellStr2ColumnRow("A2") / columnRow2CellStr`。

### 5.2 addEffect 特效族（11.0+ 推荐）
> ⚠ FR10：setCellRadius 圆角接口为 FR11 新增，FR10 无（圆角需 CSS 实现）【版本速查表 样式 类】

```javascript
_g().addEffect('highlightRow', {color:"#fce4ec"});                  // 悬浮行变色
report.addEffect('highlightCol', {...});                             // 悬浮列变色
report.addEffect('setCellFont', {cell:[1,1], color:"red", ...});     // 单元格/行字体
report.addEffect('showTooltip', {cell:[0,1], text:"提示"});           // 单元格提示（文字/图片）
report.setRowHeight(i, h) / setColWidth(j, w)                        // 行高列宽
report.setCellRadius(...)                                            // 圆角样式
```

## 6. 工具栏 / 分页 / 导出
> ⚠ FR10：报表分页接口 getCurrentPageIndex/getReportTotalPage 为 FR11 新增，FR10 无【版本速查表 JS 类】

```javascript
// 工具栏
_g().getToolbar()                      // 工具栏对象
toolbar.getWidgetByName("email")       // 工具栏按钮
btn.setVisible(false) / setEnable(false) / isVisible()

// 分页（普通报表/报表块通用）
_g().gotoPreviousPage() / gotoNextPage() / gotoLastPage() / gotoFirstPage()
_g().gotoPage(n) / getCurrentPageIndex() / getReportTotalPage()
// 报表块：_g().getWidgetByName('report0').gotoPage(2)

// 导出（JS 接口）
_g().exportReportToExcel("page")        // page/simple/sheet 三式
_g().exportReportToPDF() / exportReportToWord() / exportReportToImage()
duchamp.exportTemplate({...})           // FVS
```

## 7. 预览方式专有

| 预览 | 专有接口 |
|---|---|
| 分页预览 | `expandNodeLayer/collapseNodeLayer/expandAllNodeLayer/collapseAllNodeLayer`（树节点展开收起） |
| 数据分析 | 同上 + `centerReport` |
| 填报预览 | `getWidgetByCell/getWidgetsByName`、`appendReportRC/appendReportRow/deleteReportRC/deleteRows`（插删行）、`refreshAllSheets/loadSheetByIndex/loadSheetByName`（sheet 切换）、`verifyReport/verifyAndWriteReport/writeReport`（校验提交） |

## 8. 图表对象接口
> ⚠ FR10：轮播统一接口 unifiedSwitchCarouselChart() 为 FR11 新增；FR10 用各图表自有轮播设置【版本速查表 图表 类】
> ⚠ FR10：getLayerIndex/saveAsImage/drillUp 地图接口为 FR11 11.0.2+ 新增；FR10 无【版本速查表 图表 类】

```javascript
var chart = FR.Chart.WebUtils.getChart("A1");     // 容器
var van = chart.getChartWithIndex(0);              // 第一个图
chart.getCurrentChartIndex()                       // 当前切换索引
van.series[i].points[j]                            // 系列/数据点（category/name/value/visible）
van.setSeriesVisible(i, false)                     // 隐藏系列
van.sortChart(...)                                 // 排序
van.openAutoTooltip(interval) / stopAutoTooltip() / moveOnAutoTooltip()  // 提示轮播
van.setMapZoom(level) / getZoom() / getCenter() / panTo(...)             // 地图
van.saveAsImage()                                  // 导出图片
VanCharts.unifiedSwitchCarouselChart(idx)          // 多图统一切换
van.drillDown(...)                                 // 钻取
```

数据点属性：`category`（分类名）、`name`（系列名）、`value`、`visible`——自定义标签/提示 JS 用 `this.value` 等。

## 9. FVS 组件接口要点
> ⚠ FR10：FR10 获取全部控件用 name_widgets，FR11 推荐 getAllWidgets()【版本速查表 JS 类】

- 页面接口：`duchamp` 系列（§3.4）+ `getAllWidgets/getWidgetByName`
- Tab 组件：`getShowIndex/showCardByIndex/setTabVisible/setTitleVisible`
- 表格组件分页：`gotoPage/getCurrentPageIndex/getReportTotalPage`
- 三维组件：`getDataLayers/getMeshByName/setPosition/setRotation/setScaling/focus/refreshData/subscribeMarkerData`；模型轨迹 `rotateTo/moveTo/scaleTo`（IMeshAnimationInfo 配置）
- 网页框通信：`postMessage/addPostMessageListener`（受 `onlyCommunicateWithOrigins` 域白名单限制）
- 模板分页（story）：`switchStory/nextStory/previousStory/showStory/hideStory`

## 10. 移动端专有

```javascript
Mobile.getDeviceInfo()      // 设备信息
FR.location(...)            // 定位
```

H5/App 工具栏只支持排序；图表悬浮元素不支持；触屏控件交互差异见移动端文档。

## 11. 常见报错速查
> ⚠ FR10：大数据集导出接口 directExportToExcel 为 FR11 新增，FR10 用后台导出 API【版本速查表 导出 类】

| 报错/现象 | 处理 |
|---|---|
| 无法读取未定义的属性（Cannot read property of undefined） | 取控件/组件时机太早（渲染未完成）——setTimeout 包裹；或对象名错误 |
| 错用高版本接口报错 | 查接口版本要求；低版本环境用替代方案 |
| setCellValue 赋值不生效 | 填报单元格要控件态；或赋值后未触发重算——用控件 setValue 替代 |
| 大数据集导出 token 超时 | 会话超时，延长 session 有效期 |
| FR.remoteEvaluate 取不到数据 | 平台「脚本调用公式限制」未放行 |

## 来源

- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/JS API-4333.md / JS API兼容说明 / JS API接口汇总-4327.md
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/全局接口/（全局接口-_g、全局接口-FR-4614、全局接口-FS、FR.Msg-4495、FR.ajax、FR.doURLPrint、FR对象使用说明、移动端专有）
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/控件接口/（获取控件-4494、控件通用-4495族、下拉框/复选/按钮/日期专有、控件接口汇总）
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/表格接口/（表格对象接口-4895、单元格对象接口、表格行列对象接口、样式属性style、addEffect 族：highlightRow/setCellFont/showTooltip/setCellRadius、修改行高列宽接口、跑马灯接口、隐藏滚动条接口、表格接口汇总）
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/工具栏接口/（工具栏接口-4546、通用、邮件按钮专有、汇总）
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/报表分页接口/（普通报表分页接口、报表块分页接口）
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/报表导出接口 / 普通报表接口汇总 / 决策报表接口汇总 / 获取组件接口 / 组件通用接口 / Tab组件接口
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/图表接口/（图表对象接口-4893、图表对象属性、图表特效接口-4894、图表接口汇总）
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/FVS可视化看板/（FVS页面接口、FVS图表接口、FVS三维组件接口、FVS模型轨迹运动接口、FVS-Tab组件历史接口、FVS表格组件分页历史接口、FVS模板分页历史接口、FVS网页框与页面通信接口）
- ares_wiki/sources/finereport-helpdoc/pages/二次开发/JS API/二次开发常见问题

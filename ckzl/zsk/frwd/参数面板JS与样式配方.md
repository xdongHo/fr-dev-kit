---
keywords: [JS赋值, JS清空控件, reset, 默认全选, 自动查询, parameterCommit, 日期联动JS, CSS控件样式, 隐藏参数面板, 弹窗回填, showDialog, localStorage缓存参数, 下拉框自动展开, 水印, 视图树展开, 参数组合]
---
<!--
KB_INDEX: {
  "title": "参数面板 JS 与样式配方（官方帮助文档融合）",
  "stage": "knowledge",
  "tags": ["FR11", "JS", "参数面板", "官方文档沉淀"],
  "keywords": ["getWidgetByName", "setValue", "reset", "setVisible", "parameterCommit", "doSelectAll", "changeAllState", "setWaterMark", "FR.showDialog", "FR.closeDialog", "localStorage缓存查询参数", "下拉框自动展开", "onTriggerClick", "CSS修改控件样式", "参数面板高度", "collapse", "expand"],
  "summary": "参数面板/控件 JS 增强配方集：控件获取赋值清空、默认全选、自动查询、日期区间联动、动态显隐控件与面板高度、面板收合、弹窗选择回填、localStorage 缓存查询参数、下拉框自动展开/悬浮实际值/一键展开视图树、CSS 控件样式选择器。融合 ares_wiki 官方帮助文档 20+ 页。",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 6 处）"
  }
-->

# 参数面板 JS 与样式配方

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 6 处）

> 融合 FineReport 11.0 官方帮助文档「参数面板 JS 系列 + 控件样式 + 参数接口」20+ 页。全部配方可直接粘贴到控件事件/面板事件。

## 1. 控件基础操作 JS

### 1.1 获取控件（两条路径）
> ⚠ FR10：FVS（FineVis）可视化看板为 FR11 独有（11.0+装插件），FR10 完全不支持——大屏需求 FR10 只能用决策报表+绝对布局模拟【版本速查表 FVS 类】
> ⚠ FR10：getParameterContainer() 参数容器接口为 FR11 11.0+ 新增，FR10 用 this.options.form 或 widget 对象层级获取【版本速查表 参数 类】
> ⚠ FR10：_g() 在 FR10 中方法较少（主要是填报场景）；FR11 扩展为主要全局接口【版本速查表 JS 类】
> ⚠ FR10：FR11 已废弃 contentPane（可用但不推荐），统一改用 _g() 接口；FR10 仍以 contentPane 为主要方式【版本速查表 JS 类】

```javascript
// 参数面板控件（cpt 普通报表）
var w = this.options.form.getWidgetByName("state");

// 参数面板控件（新版接口，11.0+，frm/FVS 通用）
var w2 = _g().getParameterContainer().getWidgetByName("state");

// 填报单元格控件
var w3 = _g().getWidgetByCell("A1");   // 或 contentPane.getWidgetByCell
```

### 1.2 赋值 / 取值 / 清空 / 显隐

```javascript
var state = this.options.form.getWidgetByName("state");
var username = this.options.form.getWidgetByName("username").getValue();
if (!username) { state.setValue(2); } else { state.setValue(1); }
```

- 多选下拉树赋值要数组形式：`getWidgetByName('treeComboBox2').setValue([['02'],['05']])`
- 清空单个：`w.reset()`（重置为默认值）或 `w.setValue("")`
- 清空全部（遍历面板）：

```javascript
$.each(this.options.form.name_widgets, function(i, item) {
    if (item.getType() !== 'label') { item.reset(); }
});
```

- 显隐：`w.setVisible(true / false)`；联动标签一并显隐（移动端标签名称属性）
- 水印：`w.setWaterMark('请输入关键字')`
- 修改按钮文字：`getWidgetByName("button").setValue("显示所有数据")`

### 1.3 默认全选

```javascript
// 下拉复选框（事件内 this 即控件）
this.doSelectAll();

// 复选按钮组
this.changeAllState();
```

### 1.4 自动查询（免点查询按钮）
> ⚠ FR10：标签控件、列表控件为 FR11 11.0 新增控件类型，FR10 无（需用下拉框/复选框替代）【版本速查表 参数 类】

```javascript
_g().parameterCommit();   // 控件编辑结束事件里触发，修改参数后自动查询
```

常与"显示/隐藏切换按钮"组合：按钮事件里改标签控件值+改按钮文字+`_g().parameterCommit()`，配条件属性按标签值显隐数据。

## 2. 日期区间 JS 配方

### 2.1 一键赋周/月/季/年起止

```javascript
// 周报
var K1 = '${=dateInWeek(TODAY(),1)}';     // 本周一
var K2 = '${=dateInWeek(TODAY(),-1)}';    // 本周日
// 月报：DATEINMONTH(TODAY(),1) / -1
// 季报：dateINQUARTER(TODAY(),1) / -1
// 年报：DATEINYEAR(TODAY(),1) / -1
this.options.form.getWidgetByName("start_time").setValue(K1);
this.options.form.getWidgetByName("end_time").setValue(K2);
```

### 2.2 起始日期编辑后结束日期自动 +7 天

```javascript
var date1 = new Date(this.getValue());
var date2 = new Date();
date2.setTime(date1.getTime() + 7 * 24 * 60 * 60 * 1000);
this.options.form.getWidgetByName("endtime").setValue(date2);
```

### 2.3 查询天数限制（开始结束间隔 ≤ N 天）

```javascript
var start = _g().getParameterContainer().getWidgetByName("startdate").getValue();
var end = _g().getParameterContainer().getWidgetByName("enddate").getValue();
var days = (Date.parse(end) - Date.parse(start)) / (24 * 60 * 60 * 1000);
if (days > 31) {
    alert("查询区间不能超过 31 天");
    return false;   // 阻止查询
}
```

## 3. 面板行为 JS

### 3.1 显示/隐藏参数面板

```javascript
// URL 参数方式（无 JS）：&__pi__=false 完全隐藏
// JS 收起/展开面板：
_g().getParameterContainer().collapse();   // 收起
_g().getParameterContainer().expand();     // 展开

// 隐藏收起小箭头（初始化后事件，面板或报表加载结束）：
$('.parameter-container-collapseimg-up').hide();
// 或彻底移除：
$('.parameter-container-collapseimg-up').remove();
```

### 3.2 动态显隐控件 + 调整面板高度

```javascript
var a = this.options.form.getWidgetByName("a");
a.setVisible(true);
// 调整面板高度（恢复原高度并重排冻结表格）
if (!window.originalParameterContainerHeightBackup) {
    window.originalParameterContainerHeightBackup = FR.parameterContainerHeight;
    window.originalContentContainerHeightBackup = $('#content-container').height();
    FR.tempParameterContainerHeight = 105;
    window.tempContentContainerHeightBackup = window.originalContentContainerHeightBackup
        + window.originalParameterContainerHeightBackup - FR.tempParameterContainerHeight;
}
setTimeout(function() {
    $('.parameter-container').css('height', window.originalParameterContainerHeightBackup);
    $('#content-container').css('top', window.originalParameterContainerHeightBackup);
    $('#content-container').css('height', window.originalContentContainerHeightBackup);
    FR.parameterContainerHeight = window.originalParameterContainerHeightBackup;
    // 冻结表格重定位
    var $tempContentPane = contentPane.$contentPane || (contentPane.curLGP && contentPane.curLGP.$sheet_container);
    if ($tempContentPane) {
        var $frozen = $(".frozen-table", $tempContentPane);
        if ($frozen && $frozen.length > 0) {
            FR.layoutFrozen($tempContentPane, $tempContentPane.offset().top);
        }
    }
}, 1000);
```

### 3.3 根据条件显示参数控件

```javascript
var province = this.options.form.getWidgetByName("province");
var thislen = this.getValue().length;
if (thislen) {
    province.setVisible(true);
    this.options.form.getWidgetByName("label3").setVisible(true);
} else {
    province.setVisible(false);
    this.options.form.getWidgetByName("label3").setVisible(false);
    alert("请选择地区");
}
```

## 4. 弹窗选择回填（主子模板）
> ⚠ FR10：FR10 中 getCellValue/setCellValue 仅填报预览可用；FR11 扩展到所有预览类型【版本速查表 JS 类】

主模板（按钮点击事件）弹出 iframe 对话框加载子模板：

```javascript
window.form = this.options.form;   // 当前 form 存全局
var $iframe = $("<iframe id='inp' name='inp' width='100%' height='100%' scrolling='no' frameborder='0'>");
$iframe.attr("src", "${servletURL}?viewlet=/doc/数据回填_弹窗.cpt&op=view");
FR.showDialog("筛选所需数据并返回", 600, 300, $iframe);
```

子模板（确认按钮事件）回填并关窗：

```javascript
var form = window.parent._g();     // 或 _g().parent
var Widget = form.getParameterContainer().getWidgetByName('类别ID');
Widget.setValue(val);
window.parent.FR.closeDialog();
window.parent.FR.destroyDialog();
```

填报场景给单元格赋值用：`window.parent._g().setCellValue(col, row, val)`。

下拉框数据量大时，同结构改造成"弹窗搜索子模板"：子模板文本控件+查询按钮 `where name like '%${if(len(id)=0,"error",id)}%'`，选中后 `parent._g().getParameterContainer().getWidgetByName("p1").setValue(val)` 回填。

## 5. 缓存查询参数（localStorage）

关闭页面时保存控件值，重开自动恢复（普通报表，加载结束事件 + 参数面板初始化后事件配合）：

```javascript
// 保存：页面关闭（unload）时把参数栏所有控件当前值存 localStorage
var fr_name = btoa(encodeURI(encodeURIComponent(reportname)));   // Base64 key
var storage = {};
$.each(this.options.form.name_widgets, function(i, w) {
    if (w.getType() !== 'label') { storage[w.getName()] = w.getValue(); }
});
localStorage.setItem(fr_name, JSON.stringify(storage));

// 恢复：初始化后事件读取并延时赋值
var storageObj = JSON.parse(localStorage.getItem(fr_name) || '{}');
setTimeout(function() {
    $.each(storageObj, function(name, val) {
        var w = _g().getParameterContainer().getWidgetByName(name);
        if (w) { w.setValue(val); }
    });
}, 500);
```

决策报表同理，控件容器为 `_g().getParameterContainer()`，body 控件用 `_g().getWidgetByName()`。

## 6. 下拉与树控件增强 JS

```javascript
// 下拉框自动展开（初始化后/编辑后）
var a = this.options.form.getWidgetByName("销售员");
a.onTriggerClick();

// 点击控件任意位置展开下拉列表（编辑前事件）
var self = this;
$('input', this.element).click(function() {
    if (self.$view.css('display') == 'none') { self.onTriggerClick(); }
});

// 下拉框悬浮显示实际值（报表加载结束，map 函数反查）
$(".fr-combo-list-item").mousemove(function() {
    var a = $(this).attr("title");
    var val = FR.remoteEvaluate("map('" + a + "','ds1',2,1)");
    if (val != "") { $(this).attr("title", val); }
});

// 一键展开视图树所有节点（t=树层级）
var t = 2;
for (var m = 1; m <= t; m++) {
    $('.fr-tree-elbow-plus').trigger('click');
    $('.fr-tree-elbow-end-plus').trigger('click');
}
// 收起
for (var m = 1; m <= t; m++) { $('.fr-tree-elbow-minus').trigger('click'); }
$('.fr-tree-elbow-end-minus').trigger('click');
```

## 7. CSS 控件样式配方

方法：获取控件 class 选择器 → 选择 CSS 属性 → 加 JS 事件（`setTimeout` 等渲染完成）注入样式。

```javascript
// 文本框边框颜色/字体（面板初始化后事件）
setTimeout(function() {
    $(".fr-texteditor").css({ "border": "1px solid red", "color": "blue" });
}, 100);

// 控件不可用但不置灰
setTimeout(function() {
    $(".ui-state-disabled").css({ "opacity": "1" });
}, 100);

// 日期控件展开框字体
setInterval(function() {
    $(".fr-datepicker").css("font-family", "Arial");
}, 1000);
```

要点：
1. 需延时注入（DOM 渲染后才存在）；日期展开框每次弹出重建，用 `setInterval` 或监听
2. 常用控件 class：`fr-texteditor`（文本）、`fr-combo-list-item`（下拉选项）、`fr-datepicker`（日期面板）、`fr-btn-控件名大写`（按钮）
3. 按钮文字竖排/换行：`$("#fr-btn-BUTTON0").html('第一行<br>第二行')`（控件名大写）
4. 修改**特定控件**样式：`$("div[widgetname='控件名']")` 定位
5. 决策报表控件透明度：`.fr-widget-container` 或直接 `.css({'opacity':0.5})`
6. 与 comm 仓通配脚本衔接：`通用格式化脚本/` 有现成 param_panel_style.py 的 build_style_css()，优先复用

## 8. Sheet 页切换 JS（面板按钮控制）

```javascript
// 跳首页（下标从 0 开始）
$(".fr-sheetbutton-container").eq(0).trigger("click");
// 跳尾页
var len = $(".fr-sheetbutton-container").length;
$(".fr-sheetbutton-container").eq(len - 1).trigger("click");
// 上一页/下一页（循环）
var index = $(".fr-sheetbutton-container").index($(".fr-sheetbutton-container-active"));
// 上一页：index>0 时 eq(index-1)，否则 eq(len-1)
// 下一页：index==len-1 时 eq(0)，否则 eq(index+1)
```

## 9. 其他面板配方

| 场景 | 配方 |
|---|---|
| 一键获取多个字段（sql 拼接） | 单元格公式 `sql("FRDemo","SELECT empname||','||sex||','||tel FROM employee where EMPid='"+B2+"'",1,1)`，JS `split(',')` 拆用 |
| 自定义填报提交按钮变大 | `_g('${sessionID}').writeReport(); FR.Msg.toast("提交成功！")` + hover `transform:scale(1.5)` |
| 参数联动层级校验 | 编辑后事件判断上级控件值：`var a=_g().getParameterContainer().getWidgetByName('货主地区').getValue(); if(!a){FR.Msg.alert("提示","请先选择地区");return false;}` |
| Tab 顺序调整 | 参数控件 Tab 顺序设置插件 |
| 面板停靠位置 | 参数面板位置调整插件 `FR.BasePane.ParamPaneAdjust11().adjustFrm('right')` |

## 10. 坑点清单

1. **setTimeout 延时**：控件/面板初始化后事件立即操作 DOM 往往失败，一律 `setTimeout` 包裹（300-1000ms）
2. **FR.remoteEvaluate** 有注入风险，服务端可禁用；能用 `sql()` 公式/单元格中转就不直调
3. **`this.options.form` 在填报事件与面板事件中语义不同**——面板事件中是参数面板 form；跨窗口传值用 `window.parent`
4. **setValue 格式必须匹配返回值类型**（数组/分隔字符串）
5. **localStorage 缓存 key**：用模板路径 Base64，避免多模板互相污染；浏览器隐私模式不支持 localStorage
6. **`__pi__=false` 隐藏面板后**控件默认值失效——需要默认值逻辑的不能用此法
7. **修改面板高度**要同步 `#content-container` 的 top/height，否则主体区错位；冻结表格需 `FR.layoutFrozen` 重排
8. **移动端**：参数面板控件事件大多支持但 DOM class 选择器（`$('.parameter-container')` 等）H5 结构不同，CSS 注入配方仅 PC 端

## 来源

- ares_wiki/sources/finereport-helpdoc/pages/参数应用/参数控件进阶/控件联动/（JS 动态隐藏参数-2938、下拉框选后复选框全选-3512、参数控件赋值-1194、面板显示对应数据-406、清空控件-1196、快速赋范围值-1992、起始日期+7天-1206、条件显隐-1195、动态年月日切换-408）
- ares_wiki/sources/finereport-helpdoc/pages/参数应用/参数控件进阶/控件查询/（弹窗回填-3127、自动查询-409、切换Sheet-2386、自定义选项弹窗-2116、sql多字段-1976、下拉框大数据量-1030、跳转指定行-2498、账号权限-3258）
- ares_wiki/sources/finereport-helpdoc/pages/参数应用/参数控件进阶/控件样式/（CSS修改控件样式-1367、一键展开视图树-4447、悬浮实际值-4143、自动展开-4852、按钮竖排-3500、任意位置展开-1899、水印-1199、自定义提交按钮-2385）
- ares_wiki/sources/finereport-helpdoc/pages/参数应用/参数入门/参数面板/（缓存查询参数-4977/5051、隐藏小箭头-4521、隐藏方法-3229、面板简介-162、位置调整-5152）
- ares_wiki/sources/finereport-helpdoc/pages/参数应用/参数控件基础/控件默认值/（JS 下拉复选框默认全选-3783、JS 复选按钮组全选-3839）
- ares_wiki/sources/finereport-helpdoc/pages/参数应用/参数控件进阶/参数控件接口-1192.md

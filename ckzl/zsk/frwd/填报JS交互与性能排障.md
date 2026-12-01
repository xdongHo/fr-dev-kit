---
keywords: [填报JS, 插入删除行JS, 填报控件JS, 填报联动, 自动匹配数据, 页面交互, 填报性能, 填报报错代码, 公式失效, 按钮过多加载慢, 复选控件多值入库, 提交防重复, 后台提交, 填报接口]
---
<!--
KB_INDEX: {
  "title": "填报JS交互与性能排障（官方帮助文档融合）",
  "stage": "knowledge",
  "tags": ["FR11", "填报", "JS", "官方文档沉淀"],
  "keywords": ["填报JS接口索引", "getWidgetByCell", "插入删除行JS", "限制插入行数", "动态插入行", "自动生成序号", "控件只能填写一次", "限制文本长度", "复选框全选", "获取扩展控件所有值", "根据控件值自动匹配", "提交防重复点击", "控制提交时间段", "逻辑删除", "不预览后台提交", "填报常见性能问题", "填报报错代码速查", "插入删除行后公式失效", "按钮过多加载慢"],
  "summary": "FR 填报 JS 交互配方集：填报 JS 接口索引、插入删除行族（限制行数/动态行/自动序号/固定末行）、控件控制族（只能填一次/长度/全选/焦点）、提交控制族（防重复/时间段/逻辑删除/后台提交）、联动自动匹配、页面交互（复制粘贴/刷新父页面/关闭窗口）；填报性能四类问题（加载慢/控件卡顿/校验慢/按钮过多）与报错代码速查表。融合 ares_wiki 官方帮助文档 60+ 页。",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 3 处）"
  }
-->

# 填报JS交互与性能排障

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 3 处）

> 融合 FineReport 11.0 官方帮助文档「填报应用/填报进阶（填报控件/填报提交/插入和删除/填报联动/页面交互）/填报常见问题/填报接口」60+ 页。

## 1. 填报 JS 接口索引
> ⚠ FR10：控件 getType()/setWaterMark()/setPopupStyle() 接口为 FR11 11.0+ 新增，FR10 无【版本速查表 参数 类】
> ⚠ FR10：FR10 中 getCellValue/setCellValue 仅填报预览可用；FR11 扩展到所有预览类型【版本速查表 JS 类】
> ⚠ FR10：_g() 在 FR10 中方法较少（主要是填报场景）；FR11 扩展为主要全局接口【版本速查表 JS 类】

公共接口（JS API 汇总）+ 填报专有接口均可在填报预览使用：

| 类 | 常用接口 |
|---|---|
| 控件 | `_g().getWidgetByCell("A1")` / `_g().getWidgetsByName("demo")` / setValue / getValue / setEnable / setVisible / setWaterMark |
| 单元格 | `_g().setCellValue(col,row,val)` / `getCellValue` / `FR.columnRow2CellStr({col,row})` |
| 工具栏 | 工具栏按钮控制/提交按钮 `_g().writeReport()` |
| 填报页面 | 删除行 `deleteRow` / 插入行 / 提交校验 |
| 消息 | `FR.Msg.alert/confirm/toast/showDialog` |

```javascript
// 扩展控件批量取值（多行填报）
var widgets = _g().getWidgetsByName("demo");
for (var i = 0; i < widgets.length; i++) { var v = widgets[i].getValue(); }
```

## 2. 插入删除行配方
> ⚠ FR10：FR11 已废弃 contentPane（可用但不推荐），统一改用 _g() 接口；FR10 仍以 contentPane 为主要方式【版本速查表 JS 类】

| 场景 | 配方 |
|---|---|
| 内置插入/删除行按钮 | 单元格按钮类型选"插入行/删除行"（删除行不支持提交入库事件） |
| 自定义插入删除按钮 | JS：`contentPane.toolbarToolbar` 或 `_g().appendRow()/deleteRow(idx)` 类 |
| 插入自定义行数/一次插入多行 | 按钮 JS 循环 appendRow 或接口传行数 |
| 固定插入/删除最后一行或多行 | `_g().appendRow(-1)` 类末尾定位 |
| 限制最大插入行数 | 按钮 JS：先 `contentPane.getCellValue` 数行数，超限 `FR.Msg.alert` return |
| 根据控件值动态插入行 | 编辑后事件按值计算行数插入 |
| 数据只剩一行不允许删除 | 删除行事件先行数判断 |
| 删除二次确认 | 删除行事件 `FR.Msg.confirm("提示","确认删除？", function(ok){ if(ok){...} })` |
| 自动生成序号并排序 | 插入后 JS 重算序号列 |
| 插入删除行后动态汇总 | 汇总公式用区间（`SUM(D2:D{row})` 动态） |
| 插入行策略 | 填报属性里"插入行策略"：原值/空白（下拉框联动场景选原值带出字典） |

⚠ **插入删除行后公式失效**：公式引用了具体行号（D5 等）插入行后引用不漂移——改用**辅助列**（`=SUM(D2)` 汇总在辅助区）或公式引用扩展格（`D2[!0]` 求和）。

## 3. 填报控件 JS 配方

| 场景 | 配方 |
|---|---|
| 只能填写一次 | 编辑结束事件锁控件：`if(this.getValue()) { this.setEnable(false); }`（配合初始化判断已有值） |
| 限制文本长度 | 文本控件校验长度，或 JS `this.getValue().length > N` 提示并清空 |
| 一键清除填报内容 | 遍历 `_g().getWidgetsByName` 逐个 reset |
| 复选按钮全选/批量操作 | `this.changeAllState()` 或遍历 setEnable |
| 复选框限制选中个数 | 状态改变事件统计选中数，超限强制取消 |
| 获取扩展控件的所有值 | §1 批量取值（getWidgetsByName 遍历） |
| 给文本框赋多个值 | setValue 数组（多选控件） |
| 控制控件可用/可见 | setEnable/setVisible（按权限/条件） |
| 设置控件焦点 | 编辑后 `_g().getWidgetByCell("D3").editFocus?` 系列焦点接口 |
| 使用填报页面控件查询 | 控件值→触发查询（填报页内嵌查询场景） |
| 单选按钮选项不同颜色/弹对话框输入 | 单选按钮 JS（HTML 选项/点击弹窗 setValue） |
| 单元格下拉树返回显示值 | 下拉树"结果返回完整层次路径"+形态，或 JS treelayer 取显示值 |

## 4. 提交控制配方

| 场景 | 配方 |
|---|---|
| 防止重复点击提交 | 提交按钮点击事件置 disabled/标志位，回调后恢复 |
| 控制提交时间段 | JS 判断当前时间范围，超窗 `return false` 阻止 writeReport |
| 防止恶意提交 | 频次限制（标志位+时间戳）+ 提交记录入库 |
| 记录填报操作 | 提交前后事件写日志表（谁/何时/动作） |
| 逻辑删除 | "删除"按钮实际发 update（标记字段 delete_flag=1），用更新提交实现 |
| 只提交修改过的数据 | "未修改不更新"开关；或 JS 动态比对 |
| 动态选择数据表提交 | 提交属性表名绑参数（动态 `${table}`——白名单） |
| 自定义提交当前行 | 按钮 JS `_g().writeReport({只提交当前行配置})` 或提交条件限定当前行 |
| 自定义提交按钮 | `_g('${sessionID}').writeReport()` + 回调 |
| 回调函数自定义提示 | 提交设置回调 JS：`if (fr_submitinfo.success) {...} else {...}` |
| 网页框内模板提交 | 网页框子模板提交事件通知父页面刷新 |
| 不预览直接后台提交 | 平台数据入口/URL 后台提交接口（不经前端渲染） |

## 5. 填报联动与自动匹配

| 场景 | 配方 |
|---|---|
| 根据控件值自动匹配数据（三法） | 方法一 value()：单元格公式 `value("ds1",2,1,$$$,1)`；方法二 `ds1.select(字段, 键=$$$)`；方法三 `sql("连接","select ... where id='"+$$$+"'",1,1)` |
| 填报联动自动生成默认值 | 编辑后事件按上级值生成下级默认 |
| 日期控件填报时自动匹配 | 日期编辑后事件按日期查库填入相关字段 |
| 控件数据字典联动（三法） | 数据集 SQL 筛选 / SQL() 函数 / value() 函数 |
| 跨 sheet 数据筛选和联动 | sheet 间无参数通道——公式跨 sheet 引用（Sheet1!A2）或 JS 跨 sheet 取值赋值 |

## 6. 页面交互配方

| 场景 | 配方 |
|---|---|
| Excel 数据复制粘贴到填报单元格 | 支持粘贴多行（模板单元格为控件态） |
| 关闭子页面时刷新父页面 / 子窗口填报后刷新父页面 | 子页提交回调 `window.parent.location.reload()` 或 `_g().parent` 刷新 |
| 切换 sheet 刷新 | sheet 切换事件（页面设置）触发刷新 |
| 填报切换单元格后立刻获得焦点 | 切格事件设置下一控件焦点 |
| 长时间未操作关闭窗口 | 定时器检测最后操作时间，超时 `window.close()` |
| 当前页刷新 | `location.reload()` 或 contentPane 刷新 |
| 钻取到子页面进行填报 | 对话框打开子填报模板，回传刷新父页 |
| 批量选择数据并打印 | 复选框选中行 → 拼打印 reportlets JSON |
| 自动滚动到最下方/最右侧 | 加载结束 `scrollTop/scrollLeft` 设置 |
| 根据 sheet 隐藏参数面板 | sheet 切换事件控制 `__pi__` 或面板高度 |

## 7. 填报性能问题（四大类）

### 7.1 页面加载慢
> ⚠ FR10：插入行局部刷新 &async_insert=true 为 FR11 11.0.2+ 新增，FR10 插入行全页刷新【版本速查表 填报 类】

| 原因 | 对策 |
|---|---|
| 数据量过大 | 分页/按需加载；行式填报 |
| 控件直接显示（编辑态全渲染） | 页面设置改"点击单元格才显示控件"（直接显示控件关闭） |
| sql()/ds1.select()/value() 取数函数过多 | 每格执行一次查询——合并 SQL/减少公式数量/用单元格中转 |
| 插入行局部刷新 | 插入行导致全表重算——控制模板规模 |

### 7.2 控件操作卡顿

| 原因 | 对策 |
|---|---|
| 控件数据字典数据量大 | 字典 SQL 加索引/限制条数/异步（下拉框异步 500 条特性利用） |
| 控件存在联动 | 联动链路长——减少联动层级/异步赋值 |
| 控件值校验慢 | 正则复杂/每格校验——简化规则 |

### 7.3 数据校验慢

- 校验过多/过于复杂：合并校验项
- 不符合校验条件的数据过多：先过滤再校验

### 7.4 按钮控件过多导致加载慢

扩展带按钮控件渲染慢（每行一个按钮）：
- 方案：**插入行/删除行改超链**（`FR.columnRow2CellStr` 定位）+ 填报插入行策略——超链渲染远快于按钮控件
- 或只给首行留按钮、新行用公式/超链

## 8. 填报报错代码速查

| 报错 | 原因与处理 |
|---|---|
| user lacks privilege or object not found | 表/字段不存在或无权限（HSQL 内置库场景常见）——核对表名/权限 |
| wrong path exists | 提交路径/连接配置错 |
| Field 'ID' doesn't have a default value | 主键字段没赋值——单元格映射补主键 |
| ArrayList cannot be cast to WriteCellAble | 自定义提交取值类型处理错（FArray 判断） |
| data truncation, data too long for column / 将截断字符串或二进制数据 | 数据超字段长度——库里扩列或前端限长 |
| No operations allowed after statement closed | 连接/语句被提前关闭（驱动版本/连接池） |
| 无法获取未定义或 null 引用的属性 'formsubmit' | 提交配置缺失/控件名错误 |
| Unknown column 'Name' in 'field list' | 字段映射与表结构不一致 |
| cannot change transaction access mode from read-only | 数据库连接只读（账号只读/事务只读）——换可写连接 |

## 来源

- ares_wiki/sources/finereport-helpdoc/pages/填报应用/填报接口/（填报JS接口说明、填报JS文档汇总）
- ares_wiki/sources/finereport-helpdoc/pages/填报应用/填报进阶/插入和删除/（插入和删除行列、插入行策略 + 14 篇 JS 配方）
- ares_wiki/sources/finereport-helpdoc/pages/填报应用/填报进阶/填报控件/（14 篇 JS 控件配方）
- ares_wiki/sources/finereport-helpdoc/pages/填报应用/填报进阶/填报提交/（14 篇提交控制配方）
- ares_wiki/sources/finereport-helpdoc/pages/填报应用/填报进阶/填报联动/（4 篇联动配方 + 根据控件值自动匹配数据 + 填报控件数据字典联动 + 跨sheet联动填报）
- ares_wiki/sources/finereport-helpdoc/pages/填报应用/填报进阶/页面交互/（15 篇页面交互配方 + 填报页面设置）
- ares_wiki/sources/finereport-helpdoc/pages/填报应用/填报常见问题/（填报常见问题、填报常见报错代码、填报常见性能问题、参数面板控件值修改后无法提交入库、复选控件多值入库不正确、按钮控件过多导致填报页面加载慢、插入删除行后公式失效）

<!--
KB_INDEX: {
  "title": "frm 决策报表/FVS 大屏类故障模式排错（99 案例融合）",
  "stage": "error-analysis",
  "tags": ["frm", "FVS", "大屏", "视频监控", "RTSP", "迁移", "轮播", "案例排错"],
  "keywords": ["FVS", "FRM", "决策报表", "大屏", "RTSP", "HLS", "FFmpegFrameGrabber", "Invalid data found", "萤石", "海康", "轮播", "JS API 不兼容", "功能覆盖差异", "WebView 二次加载", "折叠屏", "duchamp", "Chrome 依赖", "logdb"],
  "summary": "frm/FVS 全谱系：视频监控（RTSP/HLS 流地址有效期/网络重定向/流媒体插件）/ FRM→FVS 迁移差异（JS API 适配+功能覆盖清单）/ 移动端 WebView 与折叠屏 / 定时调度环境依赖（Chrome 系统库）/ 长挂载浏览器 OOM。99 工单案例融合",
  "version": "FR11 独有（FVS/FineVis 需 11.0+ 装 FineVis 插件；FR10 完全不支持）"
  }
-->

# frm 决策报表 / FVS 大屏类故障模式排错

> **适用版本**：FR11 独有（FVS/FineVis 需 11.0+ 装 FineVis 插件；FR10 完全不支持）

> 融合自 Ares Wiki 99 个真实工单案例。FVS 问题分诊：**视频类查流与网络，迁移类查差异清单，移动端查 WebView，调度类查系统依赖。**

## 一、FVS 视频监控（RTSP/HLS，案例最密集）

| 症状 | 根因与解法 | 案例 |
|------|-----------|------|
| 组件一直转圈报 `Invalid data found when processing input` | RTSP 地址是**动态临时地址**（openUrl 后缀有效期约 5 分钟），取到过期流；固定长效地址或按有效期刷新 | REPORT-170998 |
| HLS 报错但 RTMP 正常、VLC 能放 | 服务器到萤石 CDN **重定向后网络不通**（VLC 在客户端网络、FR 服务器网络不同）；查服务器出网到重定向目标 | REPORT-167857 |
| 海康 RTSP 报 `FFmpegFrameGrabber 初始化失败` | 流媒体服务/FFmpeg 环境与流参数；核对海康 RTSP 子码流与端口 | REPORT-167898 |
| 轮播第二遍监控视频显示异常 | 多 RTSP 连接复用+动态 URL 数据库更新；视频流服务器 5xx；核对流服务器会话上限 | REPORT-170464 |
| 网页框嵌套监控视频卡住 | 网页框内播放器与 FVS 事件抢占 | REPORT-168555 |
| 本地视频大 MP4 预览慢 | 未安装流媒体插件走全量下载；装流媒体插件/转码 | REPORT-167449 |
| 弹出框里视频模糊 | 弹出框用主码流所致；改子码流 | SLA-361379 |

---

## 二、FRM → FVS 迁移

### 功能覆盖差异清单（REPORT-169373，11.5.10 测试基线）
- **FVS 不支持（FRM 支持）**：周开始于、控件显示增强、模板检测助手、导出打印检测、并行取数
- 迁移前按清单核对模板用到的能力，命中即改设计或留在 FRM

### JS API 不兼容（REPORT-169795）
> ⚠ FR10：FR11 已废弃 contentPane（可用但不推荐），统一改用 _g() 接口；FR10 仍以 contentPane 为主要方式【版本速查表 JS 类】
- FRM 转 FVS 后 JS API 不兼容**需手动适配**（duchamp 体系 API 与 contentPane 体系不同）
- 迁移 checklist：超链跳转方式、控件事件、报表块刷新调用逐一适配

### 其他迁移差异
- Tab 按钮图片背景丢失（REPORT-169793）
- 超级链接新窗口跳转表现不一致=**远程设计插件版本不一致**（REPORT-171192）
- FVS 报表块冻结行不随扩展行动态生效（REPORT-170367）
- FVS 文本输入框默认 trim 首尾空格（REPORT-169721，需求确认）
- 平台访问模板超链新窗口打开方式符合设计（REPORT-169283）

---

## 三、FVS 移动端

| 症状 | 根因 | 案例 |
|------|------|------|
| iOS 客户 App 返回后短暂报错后自恢复 | WebView **容器二次加载**闪现报错；浏览器不复现；属容器行为 | REPORT-168923 |
| 折叠屏展开后被识别为 PC 端 | 设备识别按屏幕宽度 | REPORT-169270 |
| 钉钉 iOS 全界面翻译致数字显示为中文 | **钉钉翻译功能**改写文本，关翻译 | REPORT-169148 |
| iOS 带网页框模板滑不到底部 | **iOS 系统嵌套滚动限制** | REPORT-168551 |
| 快捷入口进 FVS 后返回到门户主页/快捷入口 | 应用封装返回链路 | REPORT-169538/161242 |
| 移动端保留布局日期控件弹窗异常 | 保留布局+PC 弹窗交互边界（见 参数控件查询.md §三） | REPORT-170142 |

---

## 四、FVS 定时调度/寄送

- **排程寄送失败：Chrome 系统依赖缺失**（REPORT-168418/168552）：FVS 渲染依赖 Chromium 系统库（libnss3 等），信创/精简系统装齐依赖
- 快照结果链接被后续推送覆盖（REPORT-168741）
- 客户定时重启脚本中断 8:30 调度任务（REPORT-169647）：错峰
- FVS 模板 SQL 执行记录未写 logdb（REPORT-168865）
- 邮件推送附件底部截断=固定 1920×1080（SLA-375064，见 导出打印.md §五）

---

## 五、FVS 预览/资源/环境
> ⚠ FR10：单元格富文本（同格多样式）为 FR11 新增，FR10 单元格样式单一【版本速查表 样式 类】

- **dependence/para 请求被拦截致新增组件失败**（SLA-374695）：安全设备拦截 FVS 组件依赖请求，加白
- **APISIX 重定向 CDN 后静态资源重复请求**（REPORT-167854）：网关重写静态资源路径
- 三维模板模型资源缺失组件打开失败（REPORT-170086）：资源同步
- 设计器 DPI 缩放后模板异常放大：**JxBrowser 兼容性**（REPORT-169553）
- 表格 HTML 大留白：后台宽高计算换行（REPORT-169154）
- Tab 轮播富文本监控刷新不生效：核对轮播与刷新间隔叠加（REPORT-168657）
- 实时刷新不稳定：升级 FVS 4.8.0 恢复（REPORT-170009）
- 长挂载浏览器 OOM / 三维标签 / 弹框释放：见 CPU卡死宕机性能慢.md §七
- 远程设计预览异常还原 finedb 恢复（REPORT-171057）

---

## 六、FRM 决策报表

- **加载慢：老并行取数插件未走异步线程**（REPORT-169997）：升级或启用原生并行取数（注意 FVS 不支持并行取数）
- 控件依赖报表块单元格并行回退串行（REPORT-168149，见 参数控件查询.md §三）
- 隐藏参数面板需 JS 刷新自适应（REPORT-172886）
- Informix 表锁 `Could not position within a table`（REPORT-168428）：库锁等待，环境因素
- 报表块冻结多列+空白占位大块留白（SLA-372170，见 白屏空白不显示.md §三）

---

## 典型案例索引

| 编号 | 一句话 |
|------|--------|
| REPORT-170998 | RTSP 动态地址 5 分钟过期转圈 |
| REPORT-167857 | HLS 服务器侧重定向网络不通 |
| REPORT-169373 | FVS vs FRM 功能覆盖差异清单（11.5.10） |
| REPORT-169795 | FRM→FVS JS API 需手动适配 |
| REPORT-168418/168552 | FVS 调度缺 Chrome 系统依赖 |
| REPORT-168923 | iOS WebView 二次加载闪错 |
| REPORT-169148 | 钉钉 iOS 翻译致数字变中文 |
| SLA-374695 | dependence/para 被拦截新增组件失败 |
| REPORT-169997 | FRM 并行取数老插件未走异步线程 |
| REPORT-170009 | FVS 实时刷新不稳定升 4.8.0 恢复 |
| REPORT-169553 | JxBrowser DPI 缩放兼容 |
| REPORT-168551 | iOS 网页框嵌套滚动限制 |

## 邻接
- FVS 开发知识 → comm 已有 ckzl/lc/fr11_knowledge/fvs-dashboard大屏/
- 浏览器端 OOM/崩溃 → CPU卡死宕机性能慢.md §七
- 调度推送附件 → 定时调度邮件.md

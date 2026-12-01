<!--
KB_INDEX: {
  "title": "CPU 卡死/宕机/性能慢类故障模式排错（198 案例融合）",
  "stage": "error-analysis",
  "tags": ["宕机", "CPU", "卡顿", "线程池", "Full GC", "hs_err", "SIGSEGV", "案例排错"],
  "keywords": ["hs_err_pid", "SIGSEGV", "EXCEPTION_IN_PAGE_ERROR", "0xc0000006", "线程池打满", "Lock wait timeout", "Log4j2 死锁", "Full GC 停顿", "进程消失", "502", "unhealthy", "SSH 启动进程消失", "headless", "MALLOC_ARENA_MAX", "Swap", "GSSAPI", "j2v8", "阻塞"],
  "summary": "FR/BI 卡死与宕机全谱系：JVM 原生崩溃（损坏字体/j2v8 SIGSEGV）/ 进程无声消失（SSH 启动/OOM-killer）/ 线程池打满（数据库锁等待、健康检查阻塞 FineDB、SFTP GSSAPI、Redis 后 session 转发）/ 长时间 Full GC（关 Swap）/ 环境 IO 阻塞（磁盘、日志死锁、Swift 备份）/ 业务放大（接口高频调用、模板堵塞）。198 工单案例融合",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 1 处）"
  }
-->

# CPU 卡死 / 宕机 / 性能慢类故障模式排错

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 1 处）

> 融合自 Ares Wiki 198 个真实工单案例。宕机不是一类病：先按「进程还在吗」分流，再按崩溃形态定位。

## 〇、第一步分流：进程还在不在

| 现象 | 走向 |
|------|------|
| 进程消失/闪退/起不来，fanruan.log 干净 | → 一、JVM 原生崩溃 或 二、进程被外部杀 |
| 进程在但无响应（访问卡死白屏，重启恢复） | → 三、线程池打满/阻塞 |
| 卡顿几十秒自动恢复，进程没重启 | → 四、长时间 Full GC |
| 突发无法访问后自愈，四类日志同段停滞 | → 五、环境 IO/链路阻塞 |

---

## 一、JVM 原生崩溃（hs_err_pid*.log）

### 症状
- 「服务器宕机了，重启 tomcat 起不来 / 一启动就闪退 / 进程自己没了」，fanruan.log 干净（JVM 被 OS 直接干掉）
- 目录下翻出一堆 `hs_err_pid*.log`，头部 `EXCEPTION_IN_PAGE_ERROR (0xc0000006)` 或 `SIGSEGV (0xb)`

### 模式 A：导出 PDF 触发损坏系统字体 → JVM 崩溃（SLA-363122）
- **崩溃栈 23/23 完全一致**：`sun.misc.Unsafe.getByte` → `MappedByteBuffer.load` → `MappedRandomAccessFile.init` → `TrueTypeFont.process` → `PDFExporter.insertDirectory4Windows` → `FontRegisterManager.registerFont`
- 崩溃线程名带导出上下文（如 `http-nio-8080-exec-6_..._export_段落明细表.cpt`）——每次导出 PDF 都可能崩，不是随机宕机
- **根因**：`C:\Windows\Fonts` 下存在物理损坏的字体文件（磁盘坏道），FR 导出 PDF 注册系统字体时遍历读到坏文件
- **解法**：Process Monitor 跟踪文件访问定位坏字体（实锤案例为 AIGDT__.TTF），移出字体目录重启即根治；长期治理 Windows 字体环境

### 模式 B：FVS 预计算触发 j2v8 SIGSEGV（REPORT-173861）
> ⚠ FR10：FVS（FineVis）可视化看板为 FR11 独有（11.0+装插件），FR10 完全不支持——大屏需求 FR10 只能用决策报表+绝对布局模拟【版本速查表 FVS 类】
- 升级到安全加固版后启动即崩，hs 日志问题帧集中在 `libj2v8-linux-x86_64.so`
- 三步定位：①回退版本正常；②不回退、移走崩溃日志提到的 FVS 看板文件也正常；③栈帧固定
- 解法：回退版本或移走问题 FVS 模板；联系研发按加固版复现

### 排查通用链
1. 收集全部 hs_err：看头部错误类型（0xc0000006=页面错误/IO 层；SIGSEGV=原生库）
2. 看 Problematic frame：`jvm.dll`=JVM 层；`libj2v8*.so`=FVS JS 引擎；带 `com.fr.third.com.lowagie`=PDF 导出链
3. 看 Java frames 是否每次一致——一致=确定性触发（某文件/某模板），不一致=环境随机

---

## 二、进程无声消失（无 hs_err、无 Java 栈）

### 模式 A：SSH 会话启动 Tomcat，会话退出进程消失（REPORT-168474/167397）
- MobaXterm SSH 登录后手动启动 Tomcat，断开终端后进程跟着死
- **解法**：setenv.sh 加 `-Djava.awt.headless=true` 和 `export MALLOC_ARENA_MAX=1`；长期用 systemd/nohup/守护进程托管，禁止交互式 SSH 会话内启动生产进程

### 模式 B：OS 层 OOM-killer（见 OOM内存溢出.md §二）

### 模式 C：升级后 crash-loop（反复重启 exited）
- 容器每 50-60 秒重启一轮，从没跑到 `Server startup`，每轮末尾落在 `CatalinaShutdownHook.run`
- **根因**：升级后 FVS 系插件与新内核不兼容（`NoClassDefFoundError: com/fr/plugin/wysiwyg/.../FvsTemplateParser`）→ 卡住启动 → 被健康探针 SIGTERM
- **判别**：同一份日志里同一个 jar 报两个版本号 = 升级切换点
- 解法：禁用/升级不兼容插件后再启动

---

## 三、线程池打满 / 阻塞（进程在但无响应）

### 高频根因（按案例频次）
1. **数据库锁等待拖垮线程池**（REPORT-171575）：`Lock wait timeout exceeded` → 凌晨定时任务线程长期卡住 → Tomcat 线程池打满 → 白屏卡顿；重启业务库即恢复。排查：定时任务 SQL 是否全量扫描、批量填报高锁冲突、多任务同时改同一张表；错峰执行
2. **健康检查阻塞 FineDB 连接池**（REPORT-174327）：健康接口约 2s 一次并主动访问配置库，配置库异常时约 70 个健康检查请求阻塞在 FineDB 获取连接 → 连接池耗尽 → 2 分钟无响应被探针重启（exit 137）。解法：给配置库加可用性告警；线程熔断不能替代配置库可用性
3. **SFTP GSSAPI 认证阻塞**（REPORT-173847）：地图资源加载走 SFTP，登录先试 Kerberos/GSSAPI 进入交互式认证读 stdin → 线程堆积 → 线程池 70% 告警 → 节点 unhealthy；堆栈集中卡 `GEOJSONHelper`。解法：`/etc/ssh/sshd_config` 设 `GSSAPIAuthentication no`
4. **Redis 异常后 session 转发堆积**（REPORT-169203）：凌晨 Redis 异常 → timeoutsession 残留过期会话 → 大量请求进入集群节点转发线程 → 线程池满告警但前端无异常。排查：堆栈里大量集群转发线程 + 告警前后 Redis 异常时间线
5. **控件 SQL 阻塞连接获取**（REPORT-168930）：报表打开 50 秒，单看 SQL 多在 1 秒内——真因是某控件 SQL 执行长，阻塞其他数据集在 `initConnectionAndResultAndCheckInColumns`（连接获取）阶段。排查：日志区分连接建立/数据库处理/结果集遍历三段耗时，优先优化最长控件 SQL

### 排查通用链
1. `jstack <pid>`（或 OPS 自动堆栈）数线程：大量 http-nio 卡在哪一行
2. 卡在 socket read → 查数据库锁/慢查询；卡在 Semaphore/log4j → 查日志与备份任务；卡在文件读取 → 查文件服务器
3. GC 日志排除 GC 停顿干扰（GC 正常 + 线程全卡 = 阻塞类）

---

## 四、长时间 Full GC（卡几十秒自动恢复）

### 症状（REPORT-171114 等）
- 系统卡死 15:50 恢复、16:00 又卡；进程未重启；GC 日志单次 Full GC 约 30s，GC 期间不可用、结束后自动恢复

### 处置
1. **关 Swap**（Swap 使对象扫描变慢放大 Full GC 耗时，help.fanruan.com/finereport/doc-view-4804）
2. 用物理机 CPU，虚拟化放大 GC 耗时
3. 巡检「快速修复」：宕机检测开启、堆外 NIO 内存配置、模板限制开启
4. 堆 20G 属正常范围，别盲目砍堆（砍太小会转向 OOM）

---

## 五、环境 IO / 链路阻塞（易误判为应用问题）

### 模式 A：磁盘/文件系统阻塞，突发无法访问后自愈（REPORT-169113）
- 判据四联：accesslog、fanruan.log、GC 日志、容器日志**同一时间段全部停滞**（应用根本没收到请求）→ 上层应用被下层 I/O 阻塞
- messages 日志有 XFS/磁盘阻塞记录涉及帆软线程名；Kingbase 连接异常是伴随现象不是根因
- 排查：补齐 Web 容器 accesslog + OS messages + 数据库异常时间点对比；别只看数据库报错就定根因

### 模式 B：Log4j2 日志死锁（REPORT-167386）
- 年底大访问量平台卡顿，线程卡在日志处理；客户日志级别 debug、fanruan.log 过大、根目录空间不足、80 人在线 2000 会话
- 解法：日志级别 debug→info；清理历史日志保留 3 个月；清理挂载目录空间；会话超时 1h→30min

### 模式 C：Swift 备份写日志阻塞（REPORT-171314）
- 仅 Excel 导出一直「下载中」转圈（Word/PDF 正常）；堆栈卡 `RollingFileManager.rollover` 的 Semaphore
- 解法：重启恢复；finedb 中 `fine_swift_conf_entity.backupState=0` 关 Swift 备份规避；11.5.11 修复

### 模式 D：自动备份阻塞 IO 触发集群异常提醒（REPORT-170462）
- 凌晨固定时间集群异常提醒，TCP 超时与自动备份定时任务重合，自动恢复属正常现象；按「自动备份支持调整时间」需求推进，别按端口未开放排查

### 模式 E：S3 文件服务器链路阻塞（REPORT-167734）
- FVS 预览慢且图片/插件/同步资源全慢 → 查 S3 到 FR 的网络链路、SSL 校验耗时，开 gzip 无效

---

## 六、业务/模板放大类
> ⚠ FR10：单元格富文本（同格多样式）为 FR11 新增，FR10 单元格样式单一【版本速查表 样式 类】

| 案例 | 模式 | 处置 |
|------|------|------|
| SLA-361893 | 部门调整期间 `getUserDepartmentTree` 高频调用 → http-nio 全跑起来 → CPU 4-5 核占满 + 频繁 Young GC → 登录 1-2 分钟 | 重启恢复；查 GC Young GC 频率 + top + 线程栈；核对是否刚做过组织架构调整 |
| SLA-365938 | QM/LIMS 台账 .cpt 模板导致进程堵塞频繁宕机；Catalina 报 Web 已停止仍加载类（进程未关干净） | 开模板限制防 OOM；确认原进程完全退出再重启；优化点名模板 |
| REPORT-167432 | FVS 设计器开模板卡死、调内存无效 → 真因数据连接慢（信创 chinamobiledb 连接插件） | 先查数据连接耗时，再查 plugin 目录连接类插件 |
| REPORT-169394 | 手动升级只换 FR jar 未换 JxBrowser 包 → 设计器富文本编辑稳定卡死 | 手动升级 13 个 FR jar + JxBrowser 配套包一起换 |
| REPORT-169841 | finedb 外接 DM 数据库更新 serverInit 卡住 → admin 无法登录/重置 | 重启 DM 数据库恢复；admin 与普通用户行为不一致时查 `/login/password/strategy` 前端空引用链 |
| REPORT-170044 | FVS 信创设计器内嵌浏览器加载 3 分钟、「标签页打开失败」= 45 秒超时机制正常表现 | 按环境网络/性能分流，别按模板损坏处理 |

---

## 七、浏览器端崩溃（前端，非服务端）

- **FVS 三维标签缩放系数过大**（REPORT-170227）：标签实际纹理≈4K 图片 → `webgl context lost` + 崩溃；`dynamic2DMesh updatable:true` 每帧发顶点。模板侧：降缩放系数、模型关联复制减面数、延迟渲染标签
- **FVS 弹框关闭后三维实例/iframe 不释放**（REPORT-169516）：Chrome 挂载 20 分钟崩、Firefox 不崩；DevTools 看 transferred/resources 持续涨。FVS-x4.9.0 修复；别依赖定时刷新（初始化 20s+ 影响参观）
- **360 企业安全浏览器适配**（REPORT-168462）：安全沙箱拦插件 JS + 单页进程内存限制低 + 缓存 404 资源 → 多次超链弹窗崩溃。临时：直接访问模板预览链接/改 CPT 承载；长期推动 360 侧
- **安卓电视内置浏览器挂大屏闪退**（REPORT-168405）：电视浏览器兼容问题，推荐外挂微型主机承载

---

## 典型案例索引

| 编号 | 一句话 |
|------|--------|
| SLA-363122 | 损坏 TTF 字体致导出 PDF 整进程崩溃 0xc0000006，移出坏字体根治 |
| REPORT-173861 | FVS 预计算 j2v8 SIGSEGV 宕机，回退版本/移走问题看板 |
| REPORT-174478 | 升级后 crash-loop=FVS 插件不兼容被探针杀 |
| REPORT-168474/167397 | SSH 会话启动进程随会话消失，headless+守护进程托管 |
| REPORT-171575 | MySQL 锁等待→定时任务卡→线程池满白屏 |
| REPORT-174327 | 健康检查阻塞 FineDB 连接池致无响应重启 |
| REPORT-173847 | SFTP GSSAPI 交互认证阻塞地图加载线程，sshd_config 关闭 |
| REPORT-169203 | Redis 异常后过期 session 集群转发打满线程池 |
| REPORT-168930 | 控件 SQL 阻塞连接获取，报表打开 50s |
| REPORT-171114 | 单次 Full GC 30s 卡死自恢复，关 Swap/物理机 CPU |
| REPORT-169113 | 磁盘 IO 阻塞四类日志同段停滞后自愈 |
| REPORT-167386 | Log4j2 死锁+debug 级别+日志 7G+会话 2000 |
| REPORT-171314 | Swift 备份阻塞 log4j rollover 仅 Excel 导出卡住，backupState=0 |
| REPORT-170462 | 自动备份 IO 阻塞触发凌晨集群异常提醒（正常现象） |
| SLA-361893 | getUserDepartmentTree 高频调用 CPU 打满 |
| SLA-365938 | QM/LIMS 台账模板堵塞宕机+进程未关干净 |
| REPORT-167432 | FVS 设计器卡死真因数据连接慢 |
| REPORT-169394 | 手动升级漏换 JxBrowser 致富文本卡死 |
| REPORT-169841 | DM 库 serverInit 卡住 admin 重置失败 |
| REPORT-170227/169516/168462/168405 | 浏览器端崩溃四模式（三维标签/弹框泄漏/360 适配/电视终端） |

## 邻接
- OOM/内存保护 → OOM内存溢出.md
- 数据库锁等待的 SQL 侧细节 → 数据集SQL报错.md
- 集群节点间通信/unhealthy → 集群负载与会话.md

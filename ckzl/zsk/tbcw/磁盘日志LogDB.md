<!--
KB_INDEX: {
  "title": "磁盘/日志/LogDB/ES 存储类故障模式排错（34 案例融合）",
  "stage": "error-analysis",
  "tags": ["磁盘", "日志", "LogDB", "ES", "Swift", "minio", "案例排错"],
  "keywords": ["磁盘暴增", ".trash 回收站", "Log_Level=DEBUG", "临时文件暴涨", "tomcat-logs", "logdb 日志丢失", "ES 插件", "Swift 存储", "fine_record_execute", "码值映射", "sqlTime 负值", "filebeat 重启", "日志保留周期", "Insufficient disk space"],
  "summary": "磁盘与日志存储排错：磁盘暴增溯源（minio .trash 不清理、DEBUG 日志、导出临时文件、抽取垃圾）/ logdb 与 ES/Swift 双存（ES 启用后历史在内置库、日志丢失口径）/ 日志表二次开发（码值映射、sqlTime 负值）。34 工单案例融合",
  "version": "FR10/11 通用（基础概念与操作，两版行为一致）"
  }
-->

# 磁盘 / 日志 / LogDB / ES 存储类故障模式排错

> **适用版本**：FR10/11 通用（基础概念与操作，两版行为一致）

> 融合自 Ares Wiki 34 个真实工单案例。

## 一、磁盘暴增/占满溯源（按频次排）

| 占用源 | 判据与解法 | 案例 |
|--------|-----------|------|
| **bi-minio 回收站 .trash 不自动清理** | ops 目录统计误导（看不到 .trash）；清 .trash | SLA-378857（AI 误判「日志狂刷」的反锚定卡） |
| 日志级别 DEBUG + 日志过大 | 巡检告警 `Log_Level=DEBUG`；debug→info+清理保留 3 个月（见 CPU组 §五） | SLA-376775 |
| **临时文件目录暴涨** | 大并发+大数据量导出 excel 生成大临时文件；错峰+清 temp | SLA-373550 |
| tomcat-logs 过大（bi-web7） | 历史 fanruan.log 压缩包堆积；清理归档 | SLA-382607 |
| 更新失败表未被 GC | 抽取失败反复制造垃圾；修更新失败再清 | SLA-377615 |
| 抽取数据磁盘占用异常 | 全局 GC 未完成同线程连续跑、失败更新造垃圾 | SLA-379188 |
| ES 日志占用过大 | **日志增量 × 保留周期**；调 ES 保留参数 | SLA-382236 |
| 磁盘运维统计不准 | 总量−余量=使用总量口径差异（整盘 vs 分区） | SLA-377458 |
| `Insufficient disk space 762MB` | 信创工程磁盘满，先清盘 | FDL-24328 |
| ES flood-stage read-only | 磁盘水位 95% 触发只读封锁（见 部署JVM与license.md §一） | SLA-383202 |
| 自定义上传文件到磁盘不生效 | Linux Java 权限 | SLA-375467 |
| Swift/ES 组件异常 | es 组件和 filebeat 不停重启：拿日志定位资源/配置 | SLA-381486 |

---

## 二、logdb / ES / Swift 双存陷阱

### ES 插件启用后的日志口径（SLA-381730/375424/361988）
- **历史日志仍在内置 Swift/LogDB**，ES 插件启用后只增量写 ES——查历史去内置库、查新日志去 ES，别以为一处全量
- LogDB 表更新失败且查询不可用 → 切换 ES 方案替代（SLA-361988）
- 重启后没连上 ES 组件 → 自动改用 swift 存储 logdb；ES 恢复后口径归位（SLA-381611）

### logdb 数据集使用（SLA-382851）
- logdb 数据集模板预览报 `UndeclaredThrowableException`：查过滤配置、**字段大小写**、参数为空的查询逻辑

### 日志表二次开发
- 码值映射：`fine_record_execute/operate/login` 的 type/item/operate 字段为英文简写/i18n 编码，官方映射表有缺漏（转需求，REPORT-167936）——自己做映射表时按实际日志采样补全
- `sqlTime` 为负值：服务器时间校准工具（NTP 回拨）影响（REPORT-167429），校时口径
- swift 查询大数据量丢数据 / Sync rejected queue（SLA-383240/FDL-24098）：swift 大数据量查询口径，迁 ES
- 导出记录在 exportCenter_record 不在 logdb（SLA-358297，见 导出打印.md §一）

---

## 三、日志异常信号（与邻接卡互链）

- catalina 每半分钟固定报错：伴生噪音排查（SLA-384337）
- `Could not initialize class`：类初始化失败（磁盘满/依赖冲突的下游症状，SLA-378230）
- slf4j-log4j12-1.5.3.jar 冲突：word 预览导出异常，删冲突 jar（SLA-381751）
- 磁盘满致 `NoClassDefFoundError`（SLA-379663，见 白屏空白不显示.md）

---

## 典型案例索引

| 编号 | 一句话 |
|------|--------|
| SLA-378857 | 磁盘暴增真因 minio .trash 不清理，ops 统计误导 |
| SLA-376775 | DEBUG 日志致磁盘飙升 |
| SLA-373550 | 大并发导出临时文件暴涨 |
| SLA-381730 | ES 启用后历史日志在内置 Swift |
| SLA-361988 | LogDB 不可用切 ES 方案 |
| SLA-382851 | logdb 数据集字段大小写 |
| REPORT-167936 | 日志码值映射表缺漏 |
| REPORT-167429 | sqlTime 负值=校时回拨 |
| SLA-382236 | ES 占用=增量×保留周期 |
| FDL-24328 | 磁盘 762MB 不足 |

## 邻接
- 日志死锁/级别 → CPU卡死宕机性能慢.md §五
- Swift 备份阻塞导出 → CPU卡死宕机性能慢.md §五
- ES 回退 FineIO 堆外 → 超时连接失败.md §三

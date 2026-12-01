<!--
KB_INDEX: {
  "title": "OOM 内存溢出类故障模式排错（168 案例融合）",
  "stage": "error-analysis",
  "tags": ["OOM", "内存", "JVM", "OOM-killer", "Full GC", "堆外", "容器", "案例排错"],
  "keywords": ["OutOfMemoryError", "Java heap space", "GC overhead limit", "OOM-killer", "OOMKilled", "die(137)", "OutOfDirectMemoryException", "Full GC", "Xmx", "内存负载异常", "61300111", "MemoryAlarmException", "unable to create new native thread", "PageFile too small", "页面文件太小"],
  "summary": "FR/BI 内存溢出全谱系排错：堆内 heap space（BI 抽取 worker/bi-web 分工、全量拉表、ThreadLocal 泄漏）/ OS 层 OOM-killer 与容器 OOMKilled（Xmx 超物理/cgroup）/ 堆外 Direct Memory / 假性高占用（RSS 常驻、大堆低 Full GC）/ 内存保护熔断。源自 Ares wiki 168 个工单案例（SLA/REPORT 系）",
  "version": "FR11 文档融合；FR10 差异见文中标注（共 2 处）"
  }
-->

# OOM 内存溢出类故障模式排错

> **适用版本**：FR11 文档融合；FR10 差异见文中标注（共 2 处）

> 融合自 Ares Wiki 168 个真实工单案例（SLA/REPORT 系 jira 编号）。按症状定位模式，按模式给排查链与解法。

## 〇、先分四层，别一上来就调 Xmx
> ⚠ FR10：FineKey 容器化一键部署为 FR11 新增；FR10 传统安装包部署【版本速查表 部署 类】

| 层 | 症状特征 | 现场证据 |
|----|---------|---------|
| ① JVM 堆内 | `OutOfMemoryError: Java heap space` / `GC overhead limit exceeded` | fanruan.log / GC 日志 |
| ② OS 层杀进程 | 进程消失、`OOM-killer`、Docker `die(137)` / `OOMKilled` | dmesg / 容器事件 |
| ③ 堆外/直接内存 | `OutOfDirectMemoryException`、RES 涨堆内不涨 | jcmd VM.native_memory |
| ④ 假性高占用 | 监控内存高但服务正常、堆内占用低 | GC 日志正常回收 |

---

## 一、堆内 OOM（Java heap space / GC overhead limit exceeded）

### 症状
- 页面报 `错误代码:61300111 当前系统内存负载异常；建议一段时间后重试`（com.finebi.exception.MemoryErrorException）
- 或预览报「系统内存压力过大」；日志栈 `java.lang.OutOfMemoryError: Java heap space`
- BI 集群抽取失败、抽取期间 BI 短暂打不开、几分钟后自恢复
- 老年代 97-100%、连续 Full GC 后不下降

### 高频根因（按案例频次排序）
1. **BI 抽取大表时节点分工判断错**：取数与内存现场在 **bi-engine-worker**（分批 block 65535 行迭代），不是 bi-web。堆不够的表象可能落在 worker RPC 装配侧 kryo 反序列化栈，**不等于"数据源整集物化"**——判据只有一个：给对应节点加够内存后能否抽成（SLA-370439 加到 -Xmx18g 抽 200w 成功即证内存不足而非整集物化）。
2. **SQL 全量拉表**：驱动/回退链路发出的 SQL 不带 limit（MaxCompute `alwaysFallback=true` 回退离线执行拉回 1.2 亿行全表；odps-jdbc-3.8.9 取字段信息时连数据一并取回，换帮助文档推荐的 3.2.8 无此问题）。
3. **产品泄漏类（升版可解）**：非模板计算的定时任务加载模板未清理 ThreadLocal 的 LocalMemoCache，11.5.5 修复（REPORT-162189）。
4. **导出/调度任务叠加**：凌晨高频导出 + 数据库连接失败重试 + 缓存清理任务同时挤占（SLA-362852）；定时调度集中计算触发内存熔断。
5. **单次大数据集查询**：堆内快速上涨被高负载保护拦截导致页面无法加载（REPORT-172827）。

### 排查步骤
1. 确认报错节点角色：BI 集群先分清 worker / bi-web / master——OOM 栈在哪个组件日志，扩谁。
2. GC 日志 + dump：OPS 部署默认不输出 dump 和堆栈，需手动 `jmap -dump:live,format=b,file=x.hprof <pid>`；`jmap -histo:live` 看大对象（`[B` 字节数组占 98% 需追真身引用链）。
3. 查宕机时段最接近的访问/任务记录：编辑 SQL 数据集预览、定时调度、导出任务。
4. 数据库侧反查：有没有不带 limit 的全量 SQL；驱动版本是否已知会全量取回。
5. 升级核查：ThreadLocal 泄漏等已知缺陷对照修复版本（11.5.5）。

### 解法
- **扩内存**：worker/bi-web 分别对应容器内存 + JVM 堆一起扩；只调 Xmx 不调容器限额会在第②层复发。
- **SQL 侧**：给取数 SQL 加 limit/分页；驱动降级到官方推荐版本；MaxCompute 场景评估关闭 alwaysFallback。
- **调度错峰**：定时任务、导出任务分时段错开，避免叠加；内存阈值熔断触发后查任务记录定位大户。
- **升版**：确认是否命中已知泄漏缺陷修复版本。

---

## 二、OS 层 OOM-killer / 容器 OOMKilled（die 137）

### 症状
- 进程无声消失、无 Java 异常栈；`dmesg` 有 `Out of memory: Killed process`（java pid）
- Docker 容器 `die(137)`；K8s Pod `OOMKilled`；`Memory cgroup out of memory`
- 启动期报 `os::commit_memory failed`；`unable to create new native thread`；Windows 报「页面文件太小」

### 高频根因
1. **Xmx 配置超过物理内存/容器限额**（含 K8s 中 Xmx 高于 Pod memory limit，REPORT-169337；堆+堆外+元空间总和超限）。
2. **同机多服务内存总和超物理内存**（REPORT-170646：FR+BI+中间件堆内外配置总额超物理，触发无响应和 OOM 杀进程）。
3. **削减内存后未同步调小 JVM 参数**（服务器降配重启即触发）。
4. **线程数耗尽**：`unable to create new native thread`，ulimit/页面文件不足。
5. **RocksDB/组件落盘**：`No space left on device` 属磁盘满，别当内存病治。

### 排查步骤
1. `dmesg -T | grep -i kill` 确认 OOM-killer 记录与被杀 pid。
2. 容器环境：`docker inspect` 看 OOMKilled 状态；K8s 看 `kubectl describe pod` 事件与 memory limit。
3. 核对全部 Java 进程的 Xmx/Xss/堆外配置之和 vs 物理内存（或 cgroup 限额，16GiB 限额打满即 `dmesg` 里 `Memory cgroup out of memory`）。
4. Windows：系统属性检查页面文件大小；`unable to create native thread` 查 ulimit -u 与栈内存配置。

### 解法
- **Xmx ≤ 物理内存的 60-70%**，同机多服务逐个折算总额再留余量给 OS/组件。
- K8s：`memory.limit` 必须大于 Xmx+堆外+元空间总和，预留 1-2G。
- 降配服务器先改 JVM 参数再重启；DIE 137 复发时对比容器 memory limit 与实际 RSS。

---

## 三、堆外/直接内存

### 症状
- `OutOfDirectMemoryException ... Max memory is 0`
- OS 侧 RES 持续上涨接近堆内外上限，但平台堆内占用低

### 高频根因
1. 远程设计序列化异常导致堆外泄漏（REPORT-125530）。
2. Netty/IO 分配（`fine io allocate failed`）；JNA 累积（jmap histo 可见）。
3. 堆外配置缺失或过小，默认按堆比例分配与现场预期不符。

### 解法
- 显式配置堆外上限（-XX:MaxDirectMemorySize），与容器 limit 联动核算。
- 堆外泄漏升级排查引用链（jcmd VM.native_memory summary），确认修复版本。

---

## 四、假性内存问题（高占用不降 ≠ 泄漏）

### 症状
- K8s/容器监控长期高占用告警，但服务无异常；top RES 54.5G 接近「堆 48G+堆外 5G」上限；平台内存图高位平直线。
- 服务器 buff/cache 高，应用空闲时内存占用高。

### 判据（全是 REPORT-165212/171538/171135/167923 实锤）
1. **JVM 内存图能看到正常回收**（不是不降的直线）。
2. **GC 日志正常回收**，只是大堆低访问场景 Full GC 频率低（JVM 不主动归还 OS）。
3. RSS ≈ 堆内 + 堆外 + 元空间 + 类/代码缓存，属**常驻机制**，不是泄漏。
4. 客户现场**无宕机无报错**，仅监控告警。

### 解法
- 向客户解释 RSS 常驻机制；确需降低监控值：调小 Xmx 或加 `-XX:MaxRAMPercentage` 合理配比；大堆可配定期 Full GC（如 NMT 核算后 G1 periodic）。
- K8s 监控口径核对：memory.usage_in_bytes 含 page cache，与 JVM 侧口径对齐再下结论。

---

## 五、内存保护机制触发（熔断/告警）

### 症状
- `MemoryAlarmException`、`HttpHostConnectException` 连带；TASK/WORKER_TOTAL_MEMORY_OOM；`workerCurrentMemory=workerMemoryLimit`
- 预览/推送任务部分失败；ESD 数据量保护触发但查询行数少（REPORT-170694：保护按数据量预估而非实际返回行数）

### 解法
- 熔断触发先查当日任务清单找大户，再决定扩容或限流；不要直接关保护。
- ESD 保护误报：核对预估行数逻辑与实际返回，必要时升版。

---

## 六、启动参数错配（易踩）
> ⚠ FR10：FVS（FineVis）可视化看板为 FR11 独有（11.0+装插件），FR10 完全不支持——大屏需求 FR10 只能用决策报表+绝对布局模拟【版本速查表 FVS 类】

- **两组 Xmx 同时出现**（如 setenv 与 catalina 各一份），**后置的生效**——SLA-378004 现场后置 2000m 覆盖了前面的配置，实际堆只有 2G 导致频繁 OOM。排查第一步：`ps -ef | grep java` 看最终生效参数，别只看配置文件。
- FVS 定时调度 Chromium 页面 `Protocol error: Connection closed`（REPORT-169132）：FVS 渲染组件内存不足，调 FVS 组件内存；`FVSConfig.fvsSchedulePageLoadingTimeLimit=300`（fine_conf_entity）仅适用于页面加载超时场景，不治内存。
- FVS 三维模型多次跳转后**浏览器端** OOM 崩溃（REPORT-168761）：属前端浏览器内存，引导客户刷新页面/减少三维模型并发，非服务端参数。
- FVS 远程设计保存偶发崩溃+内置浏览器 OOM（REPORT-168934）：调整设计器 FVS 内存分配后恢复。

---

## 典型案例索引（jira 编号 + 一句话）

| 编号 | 一句话 |
|------|--------|
| SLA-370439 | BI 抽取 OOM 61300111：分批取数、真因 bi-web 内存不足，扩内存即解，勿判"整集物化" |
| SLA-368070 | 抽取 OOM 现场在 worker，优先扩 worker 内存（非 bi-web） |
| SLA-368357 | MaxCompute alwaysFallback 回退离线执行不带 limit 拉全表 1.2 亿行撑爆老年代 |
| SLA-364124 | 大工程迁移导入报 Export Resource missing：目标端内存不足 agent OOM 中断，分步导入+目标端 xmx 翻倍 |
| SLA-362852 | 凌晨高频导出+Oracle 连接重试叠加致内存利用率过高 |
| SLA-378004 | 两组 Xmx 后置 2000m 生效，实际堆 2G |
| SLA-369152/170290/372493 | 堆配置超物理/cgroup 被 OOM-killer 杀 |
| SLA-382594/367107 | 容器 OOMKilled / Docker die(137) |
| SLA-372832 | unable to create new native thread |
| SLA-382466 | Windows 页面文件太小 |
| SLA-373958 | OutOfDirectMemoryException 堆外 |
| SLA-368745 | jmap histo 命中 JNA 累积 |
| SLA-377341/376856 | 老年代 97-100% 连续 Full GC 触发内存保护 |
| SLA-380264 | 导出内存激增挤垮其他模板 |
| REPORT-162189 | ThreadLocal LocalMemoCache 泄漏，11.5.5 修复 |
| REPORT-165212/171538/171135/167923 | RSS 常驻机制+大堆低 Full GC 假性高占用 |
| REPORT-169337 | K8s Xmx 高于 Pod limit 宕机 |
| REPORT-170646 | 同机多服务内存总额超物理内存 |
| REPORT-172827 | 大数据量查询触发高负载保护拦截 |
| REPORT-170694 | ESD 数据量保护误报（按预估非实际行数） |
| REPORT-169132 | FVS 定时调度 Chromium 页面关闭报错，调 FVS 内存 |
| REPORT-168934/168761 | FVS 设计器崩溃 / 三维浏览器端 OOM |
| SLA-372899 | RocksDB No space left on device（磁盘满，非内存） |

## 邻接
- 升级后 crash-loop（插件不兼容被探针杀，非 OOM）→ 升级兼容与插件.md
- 性能慢（内存是间接因素）→ CPU卡死宕机性能慢.md
- 容器/集群部署参数规划 → 部署JVM与license.md

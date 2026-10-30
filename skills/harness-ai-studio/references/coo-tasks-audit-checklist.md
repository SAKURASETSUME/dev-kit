# COO Tasks.md 审计清单

COO 产出的 tasks.md 必须在编码前经过审计。审计维度如下：

## 1. Agent 分配完整性
- [ ] 每个任务行是否标注了 `Agent: XX-Agent`？
- [ ] Agent 类型是否与任务匹配？（BE 任务→BE-Agent，FE 任务→FE-Agent，编译→Ops-Agent）
- [ ] 是否有遗漏的 Agent 阶段？（Arch、Security 常被跳过）

## 2. 调度正确性（关键——本次教训）
- [ ] BE 和 FE 是否被标记为**串行**（非并行）？
- [ ] FE 的依赖是否包含 BE 完成 + Ops 编译通过，而非仅 API Contract？
- [ ] 是否插入了 Ops 编译验证作为 BE→FE 的中间步骤？
- [ ] 反模式：`\| 4 \| BE \| ...\| 2 \|` + `\| 5 \| FE \| ...\| 2 \|` → BE/FE 并行依赖同一个 Contract，这是错误的

## 3. 实现方式一致性
- [ ] 任务描述中的技术实现是否与实际代码一致？（如 Mapper XML vs LambdaQueryWrapper）
- [ ] Param 类名、Service 方法名是否确认存在？
- [ ] 新增字段的 JSON 名称是否有契约定义？

## 4. 契约风险
- [ ] BE 和 FE 之间是否有共享的接口契约（JSON 字段名、类型、格式）？
- [ ] 如果没有显式契约，Arch-Agent 是否被安排在 BE/FE 之前产出契约？
- [ ] 风险信号：BE 和 FE 各自在任务描述中"推测"字段名

## 5. Phase 依赖
- [ ] 是否标注了 Phase 之间的依赖关系（Phase N+1 依赖 Phase N 的产出）？
- [ ] 硬门（hard gate）是否明确写在了任务描述中？
- [ ] 并行标注（`∥`）是否合理？安全默认是**不并行**

## 6. 安全与治理
- [ ] Security-Agent 是否被安排在 QA 之后、部署之前？
- [ ] 越界检查（`git diff --stat`）是否被写入了 COO 的调度步骤？

## 正确示例

```
Phase 0: Arch-Agent → 产出接口契约
Phase 1: BE-Agent（引用契约）
Phase 2: Ops-Agent → 编译验证（依赖 Phase 1）
Phase 3: FE-Agent（引用契约，依赖 Phase 2 通过）  ← 串行，有硬门
Phase 4: QA-Agent（引用契约）
Phase 5: Security-Agent
Phase 6: Ops-Agent → 部署
```

## 错误示例（本次发现的）

```
Phase 1: BE-Agent（并行）∥ FE-Agent（并行）
→ 风险：字段名不一致，缺少中间编译验证
→ 修复：加入 Arch 契约 + BE→Ops→FE 串行链
```

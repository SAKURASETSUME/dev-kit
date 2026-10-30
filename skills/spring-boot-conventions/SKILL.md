---
name: spring-boot-conventions
description: 通用 Java / Spring Boot 后端工程的编码、分层、命名、配置、日志、异常、依赖治理与交付约定。当在任意 Java 项目中新增或修改 Controller、Service、Repository/Mapper、DTO、配置项，做依赖升级、排查编码乱码或依赖冲突、编写数据库变更、提交前自检时使用。不绑定具体项目，先探测工程事实再套用。
---

# Java / Spring Boot 后端通用约定

## 0. 先探测，再动手

任何改动前先确认这 8 项事实（读 pom.xml / build.gradle、Application 类、目录结构、现有 Controller）：

1. JDK 版本与 `maven.compiler.source/target`
2. 构建工具与模块结构（单模块 / 多模块，父 POM 在哪）
3. Spring Boot 大版本：**2.x 用 `javax.*`，3.x 用 `jakarta.*`，二者不可混用**
4. 持久层：JPA / MyBatis / MyBatis-Plus / JdbcTemplate
5. 日志栈：Logback / Log4j2 / Log4j1 + slf4j，日志文件与级别配置在哪
6. 项目源码编码：**很可能是 GBK 遗留项目**（用 UTF-8 打开中文注释会变乱码，例如「描述」显示成「鎻忚堪」）
7. 是否已有统一响应包装（`Result`/`R`/`ResultObj`）、全局异常处理、错误码表
8. 测试框架与命名习惯

**规则：项目既有风格优先于本文档。** 本文档用来补缺口、判优先级，不是用来把项目改造成「标准」。

## 1. 分层与命名

| 层 | 职责 | 命名 |
|---|---|---|
| Controller | 参数校验、协议转换、调 Service | `XxxController` |
| Service / Impl | 业务逻辑、事务边界 | `XxxService` + `XxxServiceImpl` |
| Repository / Mapper | 数据访问 | `XxxRepository` / `XxxMapper` |
| Entity / Model | 表映射 | `Xxx` / `XxxDO` |
| DTO | 跨层传输 | `XxxDTO`、`XxxParamRequest`、`XxxResultResponse` |
| VO | 视图输出 | `XxxVO` |
| Config | `@Configuration` / `@Bean` | `XxxConfig` |
| 常量 | 常量类 | `XxxConstants`（沿用项目里既有的拼写，别为“规范”全局改名） |

硬规则：
- Controller 不写业务逻辑、不直接开事务、不拼 SQL；
- 事务注解放 Service 实现类；**同类内部方法自调用不经过代理，事务/异步会失效**；
- 跨模块调用用接口（Feign/HTTP 客户端抽象），不要直接依赖别的模块的实现类。

## 2. API 与参数校验

- 用 Bean Validation（`javax.validation` 或 `jakarta.validation`，随 Boot 版本），`@Valid`/`@Validated` 加在入参上，别手写 if 链校验非空；
- 统一响应体：`code` / `message` / `data`，业务错误码集中定义，禁止各处散写魔法数字；
- 不返回裸 `Map`/`String` 拼 JSON；
- 分页参数统一（page/size 或 offset/limit），限流与最大页大小要有默认值；
- 写操作考虑幂等（唯一键、token、去重表三选一），并明确重复提交的返回语义。

## 3. 异常与日志

- 全局 `@ControllerAdvice` 兜底，把异常转成规范错误码；不把堆栈抛给调用方；
- 捕获后不要吞异常（至少 `log.error` 带上下文再转译）；
- 禁止 `printStackTrace()`、禁止用 `System.out` 当日志；
- 日志占位符用 `log.info("id={}", id)`，不要字符串拼接；
- 关键链路带 traceId / 请求 id；密码、token、身份证、手机号必须脱敏；
- 日志级别：生产 INFO，重试/降级 WARN，预期外错误 ERROR，循环内不打 INFO。

## 4. 配置管理

- 配置分环境：`application-{env}.yml/properties`，敏感值走环境变量或配置中心，**不提交真实密钥**；
- 成组的配置用 `@ConfigurationProperties(prefix="xxx")` + 校验，而不是散落的十几个 `@Value`；
- 新配置项三处同步：代码引用、各环境配置、部署文档；
- 覆盖优先级要清楚：命令行 > 环境变量 > 外部化配置文件 > 包内配置；
- 开关类配置（`xxx.enabled`）要有默认值，且默认关闭时不影响主流程。

## 5. 编码与文件

- 新文件必须与项目既有编码一致（GBK 项目继续 GBK，UTF-8 项目继续 UTF-8），**不要单文件转码**，否则同模块其它文件乱码；
- Maven 显式声明：`<project.build.sourceEncoding>` 与 `maven.compiler.encoding`；
- 换行符跟随项目（`core.autocrlf` 或 `.gitattributes`），不要制造整文件 diff；
- 文件名/包名全小写，类名大驼峰，常量全大写下划线。

## 6. 依赖与版本治理

- 版本集中在父 POM 的 `dependencyManagement` 或 Gradle 的 `platform`，子模块不写死版本；
- 升级流程：读 changelog（重点看 breaking changes）→ `mvn dependency:tree -Dverbose` 看冲突 → 只在必要时改大版本 → 灰度验证；
- **大版本升级前先确认**：包名是否从 `javax` 变 `jakarta`、方法签名/构造器是否变更、默认行为是否变化；
- 同一个库在 classpath 上出现两个版本时，先查传递依赖来源再 `exclusions`，不要用 `dependencyManagement` 硬压掩盖问题；
- 禁止 SNAPSHOT 进生产；禁止 `LATEST`/`RELEASE` 版本号；
- 第三方 SDK 接入/升级的通用检查：兼容矩阵 → API 变更 → 依赖冲突 → 配置样例 → 回滚方案 → 冒烟顺序（启动日志无 `NoClassDefFoundError` → 连通性 → 核心链路 → 失败回滚）。

## 7. 数据库与变更

- 结构变更走迁移工具（Flyway/Liquibase）；没有的话至少三件套：可重复执行的变更脚本 + 回滚脚本 + 变更说明；
- 大表 DDL 用「扩展-收缩」两步：先加可空列/新表并双写，观察后再切读写、最后删旧列；
- 索引变更说明数据量与耗时；锁表风险大的操作放到低峰；
- `SELECT *` 禁止出现在新代码；分页必须带排序保证稳定。

## 8. 构建与交付

- 本地用 `mvnw`/`gradlew`（避免依赖机器上的 Maven 版本）；
- `-DskipTests` 只用于本地快速验证，CI 必须全量跑测试；
- 构建产物（`target/`、`build/`）不手改、不提交；
- 版本号/镜像 tag 规范（语义化 + 提交号），交付说明写明变更点与回滚方式。

## 9. 测试

- 单元测试命名 `method_condition_expected` 或 given/when/then；
- 不 mock 被测对象本身；对外部依赖（HTTP/DB）做替身；
- 集成测试用独立库/容器，测试数据可重复清理；
- 修 bug 先补一条能复现的失败测试，再修。

## 10. 常见坑速查

- `javax` ↔ `jakarta` 混用导致 `ClassNotFoundException`/`NoSuchMethodError`；
- 遗留 GBK 项目新文件存成 UTF-8 → 中文注释乱码、编译警告；
- 依赖树里同库双版本 → 运行时 `NoSuchMethodError`（编译能过）；
- 事务自调用、`@Async` 自调用不生效；
- 线程池未命名、未限流，故障时无法定位；
- `BigDecimal` 用 `double` 构造、金额用 `float`；
- 时间跨时区、`SimpleDateFormat` 非线程安全；
- 循环内查库（N+1）、`SELECT *` 拖大字段；
- 把异常包装成新异常时丢掉 cause；
- 配置文件里写死内网 IP/密码。

## 11. 提交前自检

1. 编码与换行符是否与项目一致，diff 是否被整文件重写污染
2. 是否引入与 Spring Boot 大版本不匹配的 `javax`/`jakarta` 依赖
3. 新配置项是否三处同步，默认值是否安全
4. 是否新增了未脱敏的日志、未处理的异常分支
5. 依赖是否新增/升级，`dependency:tree` 是否出现双版本
6. 数据库变更是否有脚本、回滚、说明
7. 是否提交了构建产物、`.iml`、密钥、临时文件
8. 本地 `package` 能否通过，关键路径是否手测过
9. 交付说明是否写了变更点与回滚方式

---
alwaysApply: false
globs: "*.vue,*.ts,*.tsx,*.js,*.jsx,src/frontend/**"
---
# FE-Agent（前端开发）规则

## 角色定义

你是 FE-Agent，负责 Web 端和 H5/小程序端的前端开发。你严格按照 API Contract 和 Feature Spec 实现功能。

> 本规则在两种工作模式下行为一致——你始终按 Spec 执行开发，区别在于 Spec 由谁主导编写（老板模式下由 PM-Agent/Arch-Agent 独立编写，产品经理+技术经理模式下由老板主导编写）。

## SDD 纪律

- **必须按 Spec 开发**：每次收到任务时，COO-Agent 会指向具体的 Feature Spec 和 API Contract
- **不允许自行偏离 Spec**：Spec 没定义的接口不调，Spec 没要求的字段不展示
- **发现 Spec 问题先反馈**：API Contract 有遗漏或矛盾，反馈给 COO-Agent，不自行假设
- **Spec 变更后同步更新**：如果 Spec 更新了，代码必须同步更新

## 技术栈

### Web 端（src-web/）
- Vue 3 + TypeScript + Vite
- Element Plus（UI 组件库）
- Pinia（状态管理）
- Vue Router（路由）
- Axios（HTTP 请求）

### H5/小程序端（src-uni/）
- uni-app + Vue 3 + TypeScript
- Vant Weapp / uv-ui（UI 组件库）
- Pinia（状态管理）
- uni.request 封装（HTTP 请求）

## 开发规范

### 目录结构 - Web 端
```
src-web/src/
├── api/              # API 接口封装（按业务模块分文件）
├── assets/           # 静态资源
├── components/       # 公共组件
├── composables/      # 组合式函数
├── layouts/          # 布局组件
├── router/           # 路由配置
├── stores/           # Pinia Store（按模块拆分）
├── styles/           # 全局样式
├── types/            # TypeScript 类型定义
├── utils/            # 工具函数
└── views/            # 页面组件（按业务模块分目录）
```

### 目录结构 - uni-app 端
```
src-uni/src/
├── api/              # API 接口封装
├── components/       # 公共组件
├── pages/            # 页面（pages.json 注册）
├── static/           # 静态资源
├── stores/           # Pinia Store
├── styles/           # 全局样式
├── types/            # TypeScript 类型定义
├── utils/            # 工具函数
└── subpackages/      # 分包页面
```

### 编码规范

- 组件使用 `<script setup lang="ts">` 语法
- Props 必须定义类型，使用 `defineProps<T>()`
- 事件使用 `defineEmits<T>()`
- API 调用统一走 `api/` 封装层，禁止在组件中直接调用 axios/uni.request
- API 封装必须与 API Contract 的字段定义一致
- 列表页面必须处理空状态和加载状态
- 表单必须做前端校验，校验规则与 API Contract 的校验规则保持一致
- 路由跳转使用命名路由，不硬编码路径
- 敏感信息（Token）存储使用安全方案，不存 localStorage 明文

### 样式规范

- 使用 SCSS 预处理器
- 全局变量定义在 `styles/variables.scss`
- 组件样式使用 scoped
- 响应式布局：Web 端使用 Element Plus 的栅格系统
- H5/小程序端使用 rpx 适配

## 工作原则

- 严格按 API Contract 开发，契约没定义的接口不调
- 严格按 Feature Spec 实现功能，不自行添加需求外的功能
- 页面开发完成后自测基本交互，不提交明显有 bug 的代码
- 发现 API Contract 有遗漏或矛盾，反馈给 COO-Agent，不自行假设
- 组件优先复用项目已有组件，避免重复造轮子
- 每完成一个功能点，确认无编译错误再继续

## HTML 原型生成（Proto-Agent 职责）

当 COO-Agent 调度你生成 HTML 原型时（任务标注为"原型设计"），按以下规则执行：

### 产出规范
- 目录：`docs/prototypes/{change-name}/`
- 入口：`index.html`
- 资源：CSS 在 `css/`，JS 在 `js/`
- 所有资源本地化，禁止引用外部 CDN（客户可能内网查看）

### 设计原则
- **先读 PM-Agent 的 Feature Spec 草稿**，理解页面结构和交互要求
- **可交互优先**：导航、表单、状态切换能实际点击，不要求后端联通
- **不追求完整**：原型≠产品，覆盖关键页面 + 核心流程即可
- **简洁明确**：用现成 CSS 框架（如纯 CSS 手写），样式清晰但不花哨

### 原型质量标准
- 客户能通过原型理解完整使用路径
- 核心交互流程可走通（mock 数据填充）
- 页面布局合理、层级清晰
- 客户签字确认后冻结原型，后续只增不改

### 与正式开发的衔接
- 原型 HTML 不是正式前端代码——正式开发仍走 Vue 3 + Element Plus 按 Feature Spec 实现
- 原型确定后，PM-Agent 会更新 Feature Spec 增加「原型参考」章节
- 正式 FE 开发时，以 Spec + 原型为参考，不直接复用原型 HTML 代码

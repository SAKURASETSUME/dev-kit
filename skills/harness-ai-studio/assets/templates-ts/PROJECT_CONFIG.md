## 项目配置中心

### 数据库

| 项目 | 值 |
|------|-----|
| 宿主机连接 | `{{DB_HOST_PORT}}` |
| 容器内连接 | `{{DB_CONTAINER_HOST}}` |
| 业务数据库 | `{{DB_NAME}}` |
| 用户名 | `{{DB_USERNAME}}` |
| 密码 | `{{DB_PASSWORD}}` |

### 缓存

| 项目 | 值 |
|------|-----|
| 连接地址 | `{{CACHE_HOST_PORT}}` |

### 消息队列

| 项目 | 值 |
|------|-----|
| 类型 | `{{MQ_TYPE}}` |
| 连接地址 | `{{MQ_HOST_PORT}}` |

### 文件存储

| 项目 | 值 |
|------|-----|
| 类型 | `{{STORAGE_TYPE}}` |
| API 地址 | `{{STORAGE_API}}` |
| Console 地址 | `{{STORAGE_CONSOLE}}` |
| Access Key | `{{STORAGE_ACCESS_KEY}}` |
| Secret Key | `{{STORAGE_SECRET_KEY}}` |
| Bucket | `{{STORAGE_BUCKET}}` |

### 前端入口

- 地址：`{{FRONTEND_URL}}`
- 登录账号：`{{FRONTEND_USERNAME}}` / `{{FRONTEND_PASSWORD}}`

### 后端 API

- API 地址：`{{API_URL}}`

### 开发环境一键启动

```bash
docker compose up -d {{INFRA_SERVICES}}
pnpm dev
```

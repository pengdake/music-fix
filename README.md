# Music Fix

基于音频指纹的智能音乐识别、元数据修复与多源搜索服务。

## 概述

Music Fix 是一个全功能的音乐文件处理平台，核心能力包括：

- **音乐识别** — 通过 AcoustID 音频指纹技术识别未知音乐文件，从 MusicBrainz 数据库获取精确元数据
- **元数据修复** — 自动为 MP3、FLAC、OggVorbis 文件写入正确的标题、艺术家和 MusicBrainz ID
- **批量处理** — 支持批量扫描目录，自动修复所有音频文件的缺失元数据
- **多源搜索** — 聚合五大音乐平台（咪咕、网易云、QQ、酷我、酷狗）的搜索结果
- **用户管理** — 完整的注册、登录、密码重置、邮箱验证体系

## 功能特性

### 核心功能

| 功能 | 描述 |
|------|------|
| 🎵 音频指纹识别 | 基于 Chromaprint + AcoustID，上传文件即可识别 |
| 🏷️ 自动标签修复 | 自动补全 MP3 (ID3)、FLAC (Vorbis Comment)、OggVorbis 元数据 |
| 📂 批量目录处理 | 扫描整个音乐目录，递归修复所有音频文件（用于 NAS/Kubernetes 批处理） |
| 🔍 多平台搜索 | 同时搜索咪咕、网易云、QQ 音乐、酷我、酷狗五大平台 |
| 👤 用户认证 | JWT + Redis Session 认证、注册、密码重置、邮箱验证 |
| ⚡ 异步高性能 | 基于 FastAPI + asyncpg + async Redis 的全异步架构 |
| 📦 容器化部署 | Docker 镜像 + GitHub Container Registry + k3s 部署清单 |

### API 端点

| 端点 | 方法 | 说明 |
|------|------|------|
| `/api/v1/music/identify` | POST | 上传音频文件返回元数据 |
| `/api/v1/music/search` | GET | 多源搜索音乐 |
| `/api/v1/auth/login` | POST | 用户登录（JWT） |
| `/api/v1/auth/register` | POST | 用户注册 |
| `/api/v1/auth/logout` | POST | 用户登出 |
| `/api/v1/auth/reset-password` | POST | 重置密码 |
| `/api/v1/auth/verify` | POST | 邮箱验证 |
| `/api/v1/users/` | GET/PATCH/DELETE | 用户信息管理 |

### 批处理模式

项目提供了独立的批处理脚本，用于在 NAS 或 Kubernetes 环境中自动扫描并修复音乐目录：

```bash
python -m app.utils.acoustid /music
```

此模式会递归遍历目录，自动识别无元数据的音频文件并写入标签。

## 技术栈

### 后端框架

| 技术 | 用途 |
|------|------|
| **FastAPI** | Web 框架 |
| **SQLAlchemy 2.0** (async) | ORM |
| **asyncpg** | PostgreSQL 异步驱动 |
| **Alembic** | 数据库迁移 |
| **Celery** | 异步任务队列 |

### 音乐处理

| 技术 | 用途 |
|------|------|
| **Chromaprint** + **AcoustID** | 音频指纹生成与匹配 |
| **MusicBrainz** | 全球音乐元数据库 |
| **Mutagen** | 音频文件元数据读写 |
| **musicdl** | 多平台音乐搜索聚合 |

### 认证与缓存

| 技术 | 用途 |
|------|------|
| **FastAPI Users** | 用户认证体系 |
| **Redis Sentinel** | 高可用缓存 + Session 存储 |
| **JWT** + **Bearer Token** | 身份验证 |
| **Passlib** (bcrypt) | 密码加密 |

### 运维部署

| 技术 | 用途 |
|------|------|
| **Docker** | 容器化 |
| **GitHub Container Registry** | 镜像托管 |
| **k3s** (Kubernetes) | 生产部署 |
| **GitHub Actions** | CI/CD 自动构建 |

## 项目结构

```
music-fix/
├── app/
│   ├── api/v1/              # API 路由层
│   │   ├── music.py         #   音乐识别/搜索端点
│   │   └── user.py          #   用户认证集成
│   ├── core/                # 核心基础设施
│   │   ├── config.py        #   Pydantic 配置管理
│   │   ├── cache.py         #   Redis 缓存抽象层（支持 Sentinel）
│   │   ├── security.py      #   JWT 认证策略
│   │   ├── handler.py       #   全局异常处理器
│   │   ├── exceptions.py    #   自定义异常
│   │   └── logger.py        #   Loguru 日志配置
│   ├── models/              # SQLAlchemy 模型
│   │   └── user.py          #   用户模型（UUID 主键）
│   ├── schemas/             # Pydantic 校验模型
│   │   ├── common.py        #   通用响应模型
│   │   ├── music.py         #   音乐元数据/搜索结果模型
│   │   └── user.py          #   用户序列化模型
│   ├── services/            # 业务逻辑层
│   │   ├── music.py         #   音乐识别与搜索服务
│   │   └── user.py          #   用户管理服务
│   ├── utils/               # 工具层
│   │   ├── acoustid.py      #   AcoustID 识别 + 元数据写入
│   │   └── music.py         #   musicdl 多源搜索封装
│   ├── db/                  # 数据库层
│   │   ├── base.py          #   SQLAlchemy DeclarativeBase
│   │   └── session.py       #   读写分离引擎/会话工厂
│   ├── dependencies/        # FastAPI 依赖注入
│   │   └── services.py      #   服务实例获取
│   ├── middlewares/         # 中间件
│   │   └── logging.py       #   请求日志（含 Trace ID）
│   ├── container.py         # 全局依赖容器
│   ├── lifespan.py          # 应用生命周期（初始化资源）
│   └── main.py              # 应用入口
├── alembic/                 # 数据库迁移
├── k3s/                     # Kubernetes 部署清单
│   ├── music-fix-job.yml    #   NAS 音乐修复批处理 Job
│   └── github-token.yml     #   GHCR 拉取凭证
├── tests/                   # 测试
│   ├── api/test_music.py    #   API 集成测试
│   └── unit/test_music_service.py  # 单元测试
├── celery_app.py            # Celery 任务配置
├── Dockerfile               # 镜像构建
├── requirements.txt         # Python 依赖
└── pytest.ini               # 测试配置
```

### 架构分层

```
┌─────────────┐  HTTP Request
│  Middleware  │  ← 日志追踪 / CORS
├─────────────┤
│  API Router │  ← 路由分发 / 参数校验
├─────────────┤
│  Service    │  ← 业务逻辑 / 缓存
├─────────────┤
│  Utils      │  ← AcoustID / musicdl / Mutagen
├─────────────┤
│  DB/Cache   │  ← PostgreSQL / Redis Sentinel
└─────────────┘
```

- **读/写分离**: 数据库支持独立的读写引擎
- **Redis Sentinel**: 生产级高可用缓存
- **依赖注入**: 通过 FastAPI `Depends` 解耦各层

## 快速开始

### 环境要求

- Python 3.10+
- PostgreSQL 14+
- Redis（含 Sentinel）
- ffmpeg
- Chromaprint (`fpcalc`)

### 本地开发

```bash
# 1. 克隆仓库
git clone https://github.com/pengdake/music-fix.git
cd music-fix

# 2. 安装依赖
pip install -r requirements.txt

# 3. 确保 fpcalc 已安装
cp fpcalc /usr/local/bin/
chmod +x /usr/local/bin/fpcalc

# 4. 修改配置 (app/core/config.py)
#    - 数据库连接信息
#    - Redis Sentinel 地址

# 5. 运行数据库迁移
alembic upgrade head

# 6. 启动服务
fastapi run app/main.py --host 0.0.0.0 --port 8000
```

### Docker 部署

```bash
# 构建镜像
docker build -t music-fix .

# 运行
docker run -p 8000:8000 \
  -v /path/to/music:/music \
  music-fix
```

### Kubernetes 批处理

用于定期扫描 NAS 中的音乐目录并修复元数据：

```bash
kubectl apply -f k3s/github-token.yml
kubectl apply -f k3s/music-fix-job.yml
```

## 配置说明

配置通过环境变量或 `app/core/config.py` 管理：

| 配置项 | 说明 | 默认值 |
|--------|------|--------|
| `ACOUSTID_API_KEY` | AcoustID API 密钥 | `Rz2fUjCuDH` |
| `MUSIC_DIR` | 音乐文件根目录 | `/music` |
| Redis Sentinel Hosts | Redis 哨兵节点 | `redis.default.svc:26379` |
| Redis 密码 | Redis 认证密码 | `abc123` |
| 数据库地址 | PostgreSQL 连接串 | `192.168.31.71:5432` |
| Auth Secret | JWT 签名密钥 | `secret` |

## API 使用示例

### 识别音乐文件

```bash
curl -X POST http://localhost:8000/api/v1/music/identify \
  -F "file=@unknown_song.mp3"
```

响应示例：
```json
{
  "code": 200,
  "message": "Metadata retrieved successfully",
  "data": {
    "artist": "周杰伦",
    "title": "七里香",
    "score": 98,
    "MUSICBRAINZ_RECORDINGID": "abc12345-..."
  }
}
```

### 搜索音乐

```bash
curl "http://localhost:8000/api/v1/music/search?keyword=七里香"
```

## 开发指南

### 运行测试

```bash
# 全部测试
pytest

# 带覆盖率报告
pytest --cov=app --cov-report=html

# 并行运行
pytest -n auto
```

### 代码规范

- 类型注解：全项目使用 Python 类型注解
- 异步优先：所有 I/O 操作使用 `async/await`
- 依赖注入：通过 FastAPI `Depends` 获取服务实例
- 错误处理：使用统一的 `ResponseModel` 响应格式

## 许可证

MIT

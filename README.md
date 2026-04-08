# HelloAgents 智能旅行助手

基于 HelloAgents、FastAPI 和 Vue 3 构建的智能旅行规划应用，集成高德地图与多 Agent 旅行计划生成能力，并支持旅行计划持久化、历史查看和结果页编辑保存。

## 功能概览

- AI 生成多日旅行计划
- 集成高德地图 POI、天气和路线能力
- 结果页可编辑景点顺序、景点信息并覆盖保存
- 后端使用 SQLite 持久化旅行计划
- 支持历史计划列表与 `result/:id` 直达链接
- 支持导出图片和 PDF

## 技术栈

### 后端

- Python 3.10+
- FastAPI
- HelloAgents
- SQLite

### 前端

- Vue 3
- TypeScript
- Vite
- Ant Design Vue

## 项目结构

```text
helloagents-trip-planner/
├─ backend/
│  ├─ app/
│  │  ├─ agents/
│  │  ├─ api/
│  │  │  ├─ main.py
│  │  │  └─ routes/
│  │  ├─ models/
│  │  └─ services/
│  │     └─ trip_plan_store.py
│  ├─ data/
│  │  └─ trip_plans.db        # 运行后自动生成
│  ├─ tests/
│  └─ requirements.txt
├─ frontend/
│  ├─ src/
│  │  ├─ services/
│  │  ├─ types/
│  │  └─ views/
│  │     ├─ Home.vue
│  │     ├─ Result.vue
│  │     └─ History.vue
│  └─ package.json
└─ README.md
```

## 快速开始

### 前置条件

- Python 3.10 或更高版本
- Node.js 16 或更高版本
- 高德地图 API Key
- 可用的 LLM API Key

### 启动后端

1. 进入后端目录

```bash
cd backend
```

2. 创建虚拟环境

```bash
python -m venv venv
```

3. 激活虚拟环境

- Git Bash

```bash
source venv/Scripts/activate
```

- PowerShell

```powershell
.\venv\Scripts\Activate.ps1
```

- cmd

```cmd
venv\Scripts\activate.bat
```

4. 安装依赖

```bash
pip install -r requirements.txt
```

5. 配置环境变量

```bash
cp .env.example .env
```

然后编辑 `backend/.env`，填入高德地图和 LLM 的配置。

6. 启动服务

```bash
python -m uvicorn app.api.main:app --reload --host 0.0.0.0 --port 8000
```

### 启动前端

1. 进入前端目录

```bash
cd frontend
```

2. 安装依赖

```bash
npm install
```

3. 配置前端环境变量

```bash
cp .env.example .env
```

4. 启动开发服务器

```bash
npm run dev
```

5. 打开浏览器访问

```text
http://localhost:5173
```

## 持久化说明

当前版本已经实现后端持久化：

- 旅行计划在生成成功后立即写入 SQLite
- 默认数据库文件路径为 `backend/data/trip_plans.db`
- 前端首次访问时会生成匿名 `device_id` 并存入 `localStorage`
- 后端使用 `X-Device-Id` 区分当前设备的历史计划
- 同一设备可以查看、打开、更新和删除自己的旅行计划

注意：

- 这是匿名设备级持久化，不是登录用户体系
- 更换浏览器或设备后，默认不会自动同步历史计划

## 前端页面路由

- `/`：首页，填写条件并生成旅行计划
- `/history`：当前设备的历史旅行计划列表
- `/result/:id`：指定旅行计划结果页
- `/result`：旧路由，当前不再作为正式数据入口

## 后端 API

### 旅行计划

- `POST /api/trip/plan`
  - 生成并持久化旅行计划
  - 需要请求头 `X-Device-Id`
- `GET /api/trip/plans`
  - 获取当前设备的历史计划列表
- `GET /api/trip/plans/{plan_id}`
  - 获取单条旅行计划详情
- `PUT /api/trip/plans/{plan_id}`
  - 覆盖更新一条旅行计划
- `DELETE /api/trip/plans/{plan_id}`
  - 删除一条旅行计划

### 其他接口

- `GET /api/trip/health`
- `GET /api/poi/...`
- `GET /api/map/...`
- `POST /api/map/route`

完整文档可访问：

```text
http://localhost:8000/docs
```

## 使用流程

1. 在首页填写目的地、日期、交通、住宿和偏好
2. 点击生成旅行计划
3. 生成成功后自动跳转到 `/result/:id`
4. 在结果页查看地图、天气、每日行程和预算
5. 如有需要，可直接编辑并保存
6. 随后可在 `/history` 中重新打开或删除历史计划

## 测试与验证

后端单测：

```bash
cd backend
python -m unittest discover -s tests -p "test_*.py"
```

前端构建验证：

```bash
cd frontend
npm run build
```

## 说明

- `backend/.env` 和 `frontend/.env` 不应提交到仓库
- `backend/data/*.db` 为本地运行数据，也不应提交
- 如果是从别的目录直接复制项目，建议重新创建虚拟环境并重新安装依赖

## 许可证

CC BY-NC-SA 4.0

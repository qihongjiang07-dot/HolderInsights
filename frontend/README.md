# HolderInsights Frontend

股东持股追踪与投资机会发现平台 - 前端

## 技术栈

- **框架**: Vue 3.5 (Composition API + `<script setup>`)
- **构建工具**: Vite 6.x
- **语言**: TypeScript 5.7
- **路由**: Vue Router 4.x
- **状态管理**: Pinia 2.x
- **UI 组件库**: Ant Design Vue 4.x
- **图表库**: ECharts 5.x
- **HTTP 客户端**: Axios
- **日期处理**: Day.js

## 项目结构

```
frontend/
├── src/
│   ├── main.ts               # Vue 应用入口
│   ├── App.vue               # 根组件
│   ├── router/
│   │   └── index.ts          # 路由配置
│   ├── views/
│   │   ├── HomeView.vue      # 首页(搜索)
│   │   ├── StockView.vue     # 个股视图
│   │   ├── HolderView.vue    # 股东视图
│   │   └── AnalysisView.vue  # 统计分析
│   ├── components/
│   │   ├── HolderTable.vue   # 股东持仓表格
│   │   ├── StockTable.vue    # 个股股东表格
│   │   ├── SearchBar.vue     # 搜索栏
│   │   └── FavoriteList.vue  # 收藏列表
│   ├── utils/
│   │   ├── request.ts        # Axios 封装
│   │   └── storage.ts        # localStorage 封装
│   ├── types/
│   │   └── index.ts          # TypeScript 类型定义
│   └── assets/
│       └── styles/
│           └── global.css    # 全局样式
├── public/
│   └── favicon.ico
├── index.html
├── vite.config.ts            # Vite 配置
├── tsconfig.json             # TypeScript 配置
└── package.json              # 依赖配置
```

## 安装依赖

```bash
cd ~/projects/HolderInsights/frontend

# 使用 npm
npm install

# 或使用 pnpm (推荐)
pnpm install
```

## 开发环境运行

```bash
# 启动开发服务器(热重载)
npm run dev

# 访问地址
http://localhost:5174
```

### 开发服务器配置

- **端口**: 5174 (避免与 TechChartPro 的 5173 冲突)
- **Host**: 0.0.0.0 (允许外部访问)
- **API 代理**: `/holder-api` → `http://100.84.99.3:3704`

## 生产环境构建

```bash
# 构建生产版本
npm run build

# 预览构建结果
npm run preview
```

构建后的文件位于 `dist/` 目录,需要部署到静态文件服务器。

## 部署配置

### 1. 构建

```bash
npm run build
```

### 2. Caddy 配置

在 `~/.config/caddy/Caddyfile` 中添加:

```caddy
:3701 {
    # HolderInsights 前端静态文件
    handle_path /holder* {
        root * /home/ivan/projects/HolderInsights/frontend/dist

        # JS/CSS 长缓存
        @js_css path *.js *.css
        header @js_css Cache-Control "public, max-age=31536000, immutable"

        # 图片短缓存
        @media path *.png *.jpg *.svg
        header @media Cache-Control "public, max-age=3600"

        # HTML 不缓存
        @html path *.html /
        header @html Cache-Control "no-cache, no-store, must-revalidate"

        # SPA 路由回退
        try_files {path} /index.html
        file_server
    }

    # HolderInsights 后端 API
    handle /holder-api* {
        uri strip_prefix /holder-api
        reverse_proxy 100.84.99.3:3704
    }
}
```

### 3. 重载 Caddy

```bash
sudo caddy-reload
```

### 4. 访问

https://ivan.spailab.com/holder

## 路由配置

| 路径          | 组件             | 说明           |
|---------------|------------------|----------------|
| `/`           | HomeView.vue     | 首页(搜索)     |
| `/stock/:code`| StockView.vue    | 个股视图       |
| `/holder/:name`| HolderView.vue  | 股东视图       |
| `/analysis`   | AnalysisView.vue | 统计分析       |

## API 接口

所有 API 请求通过 `/holder-api` 前缀代理到后端:

```typescript
import request from '@/utils/request'

// 获取个股股东数据
const data = await request.get(`/api/stock/${tsCode}/holders`)

// 获取股东持仓数据
const data = await request.get(`/api/holder/${holderName}/positions`)
```

## 开发规范

### TypeScript

- 严格模式启用
- 使用类型推断,避免过度注解
- 为组件 props 和 emits 定义类型

### Vue 组件

- 使用 Composition API + `<script setup>`
- 组件命名使用 PascalCase
- Props 使用 defineProps,Emits 使用 defineEmits
- 复杂逻辑提取到 composables

### 样式

- 使用 `<style scoped>` 避免样式污染
- 通用样式放在 `global.css`
- 遵循 BEM 命名规范

### Git 提交

- feat: 新功能
- fix: 修复 bug
- docs: 文档更新
- style: 代码格式调整
- refactor: 重构
- perf: 性能优化
- test: 测试相关

## 开发进度

- [x] 项目结构搭建
- [x] 路由配置
- [x] Axios 封装
- [x] TypeScript 类型定义
- [x] 全局样式
- [ ] 首页(搜索功能)
- [ ] 个股视图页面
- [ ] 股东视图页面
- [ ] 统计分析页面
- [ ] 收藏功能
- [ ] 响应式布局

## 相关链接

- [技术栈与架构设计](../TECH_STACK_AND_ARCHITECTURE.md)
- [后端项目](../backend/README.md)
- [Vite 文档](https://vitejs.dev/)
- [Vue 3 文档](https://vuejs.org/)
- [Ant Design Vue](https://antdv.com/)

<template>
  <a-config-provider :theme="themeConfig">
    <a-layout class="app-layout">
      <!-- 顶部导航栏 -->
      <a-layout-header class="app-header">
        <div class="header-content">
          <div class="logo">
            <h1>📊 HolderInsights</h1>
            <span class="subtitle">股东揭秘</span>
          </div>
          <a-menu
            v-model:selectedKeys="selectedKeys"
            mode="horizontal"
            :style="{ lineHeight: '64px', border: 'none', background: 'transparent' }"
          >
            <a-menu-item key="home">
              <router-link to="/">
                <HomeOutlined />
                首页
              </router-link>
            </a-menu-item>
            <a-menu-item key="stock">
              <router-link to="/stock">
                <StockOutlined />
                个股视图
              </router-link>
            </a-menu-item>
            <a-menu-item key="holder">
              <router-link to="/holder">
                <TeamOutlined />
                股东视图
              </router-link>
            </a-menu-item>
            <a-menu-item key="analysis">
              <router-link to="/analysis">
                <BarChartOutlined />
                统计分析
              </router-link>
            </a-menu-item>
          </a-menu>
        </div>
      </a-layout-header>

      <!-- 主内容区 -->
      <a-layout-content class="app-content">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </a-layout-content>

      <!-- 底部 -->
      <a-layout-footer class="app-footer">
        <div class="footer-content">
          <p>HolderInsights © 2026 - 股东持股追踪与投资机会发现平台</p>
          <p>数据来源: Tushare | 技术支持: FastAPI + Vue 3</p>
        </div>
      </a-layout-footer>
    </a-layout>
  </a-config-provider>
</template>

<script setup lang="ts">
import { ref, computed } from 'vue'
import { useRoute } from 'vue-router'
import {
  HomeOutlined,
  StockOutlined,
  TeamOutlined,
  BarChartOutlined
} from '@ant-design/icons-vue'

const route = useRoute()

// 主题配置
const themeConfig = {
  token: {
    colorPrimary: '#1890ff',
    borderRadius: 4,
  }
}

// 当前选中的菜单项
const selectedKeys = computed(() => {
  const path = route.path
  if (path === '/') return ['home']
  if (path.startsWith('/stock')) return ['stock']
  if (path.startsWith('/holder')) return ['holder']
  if (path.startsWith('/analysis')) return ['analysis']
  return ['home']
})
</script>

<style scoped>
.app-layout {
  min-height: 100vh;
}

.app-header {
  background: #001529;
  padding: 0;
  position: sticky;
  top: 0;
  z-index: 999;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.header-content {
  max-width: 1400px;
  margin: 0 auto;
  padding: 0 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  display: flex;
  align-items: baseline;
  gap: 12px;
}

.logo h1 {
  margin: 0;
  color: #fff;
  font-size: 24px;
  font-weight: 600;
}

.logo .subtitle {
  color: rgba(255, 255, 255, 0.65);
  font-size: 14px;
}

.app-content {
  padding: 24px;
  background: #f0f2f5;
  min-height: calc(100vh - 64px - 69px);
}

.app-footer {
  text-align: center;
  background: #001529;
  color: rgba(255, 255, 255, 0.65);
}

.footer-content p {
  margin: 4px 0;
  font-size: 14px;
}

/* 路由过渡动画 */
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>

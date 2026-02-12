import { createRouter, createWebHistory } from 'vue-router'
import type { RouteRecordRaw } from 'vue-router'

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    name: 'Home',
    component: () => import('@/views/HomeView.vue'),
    meta: {
      title: '首页 - HolderInsights'
    }
  },
  {
    path: '/stock',
    name: 'StockList',
    component: () => import('@/views/StockView.vue'),
    meta: {
      title: '个股视图 - HolderInsights'
    }
  },
  {
    path: '/stock/:code',
    name: 'StockDetail',
    component: () => import('@/views/StockView.vue'),
    meta: {
      title: '个股详情 - HolderInsights'
    }
  },
  {
    path: '/holder',
    name: 'HolderList',
    component: () => import('@/views/HolderView.vue'),
    meta: {
      title: '股东视图 - HolderInsights'
    }
  },
  {
    path: '/holder/:name',
    name: 'HolderDetail',
    component: () => import('@/views/HolderView.vue'),
    meta: {
      title: '股东详情 - HolderInsights'
    }
  },
  {
    path: '/analysis',
    name: 'Analysis',
    component: () => import('@/views/AnalysisView.vue'),
    meta: {
      title: '统计分析 - HolderInsights'
    }
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    redirect: '/'
  }
]

const router = createRouter({
  history: createWebHistory('/holder/'),
  routes,
  scrollBehavior() {
    return { top: 0 }
  }
})

// 路由守卫 - 设置页面标题
router.beforeEach((to, _from, next) => {
  if (to.meta.title) {
    document.title = to.meta.title as string
  }
  next()
})

export default router

<template>
  <div class="page-container">
    <div class="home-hero">
      <h1 class="hero-title">📊 HolderInsights</h1>
      <p class="hero-subtitle">股东持股追踪与投资机会发现平台</p>
      <p class="hero-description">
        实时追踪上市公司前十大流通股东变化,发现机构投资者动向,洞察市场投资机会
      </p>
    </div>

    <div class="search-section">
      <a-tabs v-model:activeKey="searchType" centered size="large">
        <a-tab-pane key="stock" tab="搜索个股">
          <div class="search-container">
            <a-auto-complete
              v-model:value="stockKeyword"
              :options="stockOptions"
              placeholder="请输入股票代码或名称(如 000001.SZ 或 平安银行)"
              size="large"
              style="width: 100%; max-width: 600px"
              @search="handleStockSearch"
              @select="handleStockSelect"
            >
              <template #option="{ value, label }">
                <div class="search-option">
                  <span class="option-label">{{ label }}</span>
                  <span class="option-value">{{ value }}</span>
                </div>
              </template>
            </a-auto-complete>
            <a-button
              type="primary"
              size="large"
              :icon="h(SearchOutlined)"
              @click="goToStock"
              :disabled="!stockKeyword"
            >
              查询
            </a-button>
          </div>
        </a-tab-pane>

        <a-tab-pane key="holder" tab="搜索股东">
          <div class="search-container">
            <a-auto-complete
              v-model:value="holderKeyword"
              :options="holderOptions"
              placeholder="请输入股东名称(如 中国太平洋人寿保险)"
              size="large"
              style="width: 100%; max-width: 600px"
              @search="handleHolderSearch"
              @select="handleHolderSelect"
            >
              <template #option="{ value }">
                <div class="search-option">
                  <span class="option-label">{{ value }}</span>
                </div>
              </template>
            </a-auto-complete>
            <a-button
              type="primary"
              size="large"
              :icon="h(SearchOutlined)"
              @click="goToHolder"
              :disabled="!holderKeyword"
            >
              查询
            </a-button>
          </div>
        </a-tab-pane>
      </a-tabs>
    </div>

    <div class="features-section">
      <h2 class="section-title">核心功能</h2>
      <a-row :gutter="[24, 24]">
        <a-col :xs="24" :sm="12" :md="6">
          <a-card hoverable>
            <template #cover>
              <div class="feature-icon">
                <StockOutlined style="font-size: 48px; color: #1890ff" />
              </div>
            </template>
            <a-card-meta title="个股视图" description="查看任意股票的前十大流通股东,追踪持仓变化" />
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="12" :md="6">
          <a-card hoverable>
            <template #cover>
              <div class="feature-icon">
                <TeamOutlined style="font-size: 48px; color: #52c41a" />
              </div>
            </template>
            <a-card-meta title="股东视图" description="查看机构投资者持仓组合,发现投资逻辑" />
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="12" :md="6">
          <a-card hoverable>
            <template #cover>
              <div class="feature-icon">
                <BarChartOutlined style="font-size: 48px; color: #faad14" />
              </div>
            </template>
            <a-card-meta title="统计分析" description="按股东类型聚合统计,分析市场资金流向" />
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="12" :md="6">
          <a-card hoverable>
            <template #cover>
              <div class="feature-icon">
                <StarOutlined style="font-size: 48px; color: #f5222d" />
              </div>
            </template>
            <a-card-meta title="收藏功能" description="收藏关注的股票和股东,快速访问" />
          </a-card>
        </a-col>
      </a-row>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, h } from 'vue'
import { useRouter } from 'vue-router'
import {
  SearchOutlined,
  StockOutlined,
  TeamOutlined,
  BarChartOutlined,
  StarOutlined
} from '@ant-design/icons-vue'
import request from '@/utils/request'

const router = useRouter()

// 搜索类型
const searchType = ref<'stock' | 'holder'>('stock')

// 股票搜索
const stockKeyword = ref('')
const stockOptions = ref<Array<{ value: string; label: string }>>([])

async function handleStockSearch(value: string) {
  if (!value || value.length < 1) {
    stockOptions.value = []
    return
  }

  try {
    const response: any = await request.get('/api/search/suggestions', {
      params: { q: value, type: 'stock', limit: 10 }
    })
    stockOptions.value = response.map((item: any) => ({
      value: item.value,
      label: item.label
    }))
  } catch (error) {
    console.error('Failed to search stocks:', error)
    stockOptions.value = []
  }
}

function handleStockSelect(value: string) {
  stockKeyword.value = value
}

function goToStock() {
  if (stockKeyword.value) {
    router.push(`/stock/${stockKeyword.value}`)
  }
}

// 股东搜索
const holderKeyword = ref('')
const holderOptions = ref<Array<{ value: string }>>([])

async function handleHolderSearch(value: string) {
  if (!value || value.length < 1) {
    holderOptions.value = []
    return
  }

  try {
    const response: any = await request.get('/api/search/suggestions', {
      params: { q: value, type: 'holder', limit: 10 }
    })
    holderOptions.value = response.map((item: any) => ({
      value: item.value
    }))
  } catch (error) {
    console.error('Failed to search holders:', error)
    holderOptions.value = []
  }
}

function handleHolderSelect(value: string) {
  holderKeyword.value = value
}

function goToHolder() {
  if (holderKeyword.value) {
    router.push(`/holder/${encodeURIComponent(holderKeyword.value)}`)
  }
}
</script>

<style scoped>
.page-container {
  max-width: 1200px;
  margin: 0 auto;
}

.home-hero {
  text-align: center;
  padding: 60px 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-radius: 12px;
  margin-bottom: 48px;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.2);
}

.hero-title {
  font-size: 48px;
  font-weight: 700;
  margin-bottom: 16px;
  color: #fff;
}

.hero-subtitle {
  font-size: 24px;
  font-weight: 500;
  margin-bottom: 12px;
  opacity: 0.95;
}

.hero-description {
  font-size: 16px;
  opacity: 0.85;
  max-width: 700px;
  margin: 0 auto;
}

.search-section {
  background: #fff;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  margin-bottom: 48px;
}

.search-container {
  display: flex;
  gap: 16px;
  justify-content: center;
  align-items: center;
  margin-top: 24px;
}

.search-option {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}

.option-label {
  font-weight: 500;
}

.option-value {
  color: #999;
  font-size: 12px;
}

.features-section {
  margin-bottom: 48px;
}

.section-title {
  font-size: 28px;
  font-weight: 600;
  text-align: center;
  margin-bottom: 32px;
  color: #262626;
}

.feature-icon {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 120px;
  background: #f0f2f5;
}

@media (max-width: 768px) {
  .hero-title {
    font-size: 32px;
  }

  .hero-subtitle {
    font-size: 18px;
  }

  .hero-description {
    font-size: 14px;
  }

  .search-container {
    flex-direction: column;
  }

  .search-container .ant-input-affix-wrapper,
  .search-container .ant-btn {
    width: 100%;
  }
}
</style>

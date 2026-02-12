<template>
  <div class="stock-view">
    <!-- 无股票代码时的提示 -->
    <div v-if="!stockCode" class="empty-state">
      <a-empty description="请从首页搜索并选择股票">
        <a-button type="primary" @click="goHome">返回首页</a-button>
      </a-empty>
    </div>

    <!-- 加载状态 -->
    <div v-else-if="loading" class="loading-container">
      <a-spin size="large" tip="加载中..." />
    </div>

    <!-- 股票详情 -->
    <div v-else-if="stockData" class="stock-detail">
      <!-- 头部信息 -->
      <div class="stock-header">
        <div class="header-left">
          <h1 class="stock-title">
            <StockOutlined />
            {{ stockCode }}
          </h1>
          <a-tag color="blue">前十大流通股东</a-tag>
        </div>
        <div class="header-right">
          <a-space>
            <a-select
              v-model:value="selectedEndDate"
              placeholder="选择报告期"
              style="width: 200px"
              @change="handleEndDateChange"
            >
              <a-select-option v-for="date in endDates" :key="date" :value="date">
                {{ formatDate(date) }}
              </a-select-option>
            </a-select>
            <a-button :icon="h(ReloadOutlined)" @click="refreshData">刷新</a-button>
            <a-button :icon="h(StarOutlined)">收藏</a-button>
          </a-space>
        </div>
      </div>

      <!-- 统计卡片 -->
      <a-row :gutter="16" class="stats-cards">
        <a-col :xs="24" :sm="8">
          <a-card>
            <a-statistic
              title="股东总数"
              :value="stockData.total_count"
              suffix="位"
              :value-style="{ color: '#1890ff' }"
            >
              <template #prefix>
                <TeamOutlined />
              </template>
            </a-statistic>
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="8">
          <a-card>
            <a-statistic
              title="总持股数"
              :value="totalHoldAmount"
              suffix="股"
              :value-style="{ color: '#52c41a' }"
            >
              <template #prefix>
                <RiseOutlined />
              </template>
            </a-statistic>
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="8">
          <a-card>
            <a-statistic
              title="总持股比例"
              :value="totalHoldRatio"
              suffix="%"
              :precision="2"
              :value-style="{ color: '#faad14' }"
            >
              <template #prefix>
                <PercentageOutlined />
              </template>
            </a-statistic>
          </a-card>
        </a-col>
      </a-row>

      <!-- 图表和表格 -->
      <a-row :gutter="16" class="content-section">
        <!-- 持股比例饼图 -->
        <a-col :xs="24" :lg="10">
          <a-card title="持股比例分布" :bordered="false">
            <div ref="chartRef" class="chart-container"></div>
          </a-card>
        </a-col>

        <!-- 股东列表表格 -->
        <a-col :xs="24" :lg="14">
          <a-card title="股东明细" :bordered="false">
            <a-table
              :columns="columns"
              :data-source="stockData.holders"
              :pagination="false"
              :scroll="{ x: 800 }"
              size="middle"
            >
              <template #bodyCell="{ column, record, index }">
                <template v-if="column.key === 'index'">
                  {{ index + 1 }}
                </template>
                <template v-else-if="column.key === 'holder_name'">
                  <a @click="goToHolder(record.holder_name)">
                    {{ record.holder_name }}
                  </a>
                </template>
                <template v-else-if="column.key === 'holder_type'">
                  <a-tag :color="getHolderTypeColor(record.holder_type)">
                    {{ record.holder_type || '未知' }}
                  </a-tag>
                </template>
                <template v-else-if="column.key === 'hold_amount'">
                  {{ formatNumber(record.hold_amount) }}
                </template>
                <template v-else-if="column.key === 'hold_float_ratio'">
                  {{ record.hold_float_ratio?.toFixed(2) }}%
                </template>
                <template v-else-if="column.key === 'hold_change'">
                  <span
                    :class="{
                      'change-positive': record.hold_change > 0,
                      'change-negative': record.hold_change < 0,
                      'change-neutral': record.hold_change === 0
                    }"
                  >
                    {{ formatChange(record.hold_change) }}
                  </span>
                </template>
              </template>
            </a-table>
          </a-card>
        </a-col>
      </a-row>
    </div>

    <!-- 错误状态 -->
    <div v-else class="error-state">
      <a-result status="warning" title="未找到数据">
        <template #subTitle>
          股票代码 {{ stockCode }} 暂无股东数据，请检查代码是否正确或稍后再试
        </template>
        <template #extra>
          <a-button type="primary" @click="goHome">返回首页</a-button>
        </template>
      </a-result>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, watch, h, nextTick } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import {
  StockOutlined,
  TeamOutlined,
  RiseOutlined,
  PercentageOutlined,
  StarOutlined,
  ReloadOutlined
} from '@ant-design/icons-vue'
import * as echarts from 'echarts'
import type { ECharts } from 'echarts'
import request from '@/utils/request'

// 路由
const route = useRoute()
const router = useRouter()

// 数据定义
interface Holder {
  holder_name: string
  holder_type: string | null
  hold_amount: number | null
  hold_float_ratio: number | null
  hold_change: number | null
  end_date: string
}

interface StockHolderData {
  ts_code: string
  end_date: string
  holders: Holder[]
  total_count: number
}

// 响应式数据
const stockCode = computed(() => route.params.code as string)
const loading = ref(false)
const stockData = ref<StockHolderData | null>(null)
const endDates = ref<string[]>([])
const selectedEndDate = ref<string>('')
const chartRef = ref<HTMLElement>()
let chartInstance: ECharts | null = null

// 表格列定义
const columns = [
  {
    title: '排名',
    key: 'index',
    width: 70,
    align: 'center' as const
  },
  {
    title: '股东名称',
    key: 'holder_name',
    dataIndex: 'holder_name',
    ellipsis: true,
    width: 200
  },
  {
    title: '股东类型',
    key: 'holder_type',
    dataIndex: 'holder_type',
    width: 120,
    align: 'center' as const
  },
  {
    title: '持股数量(股)',
    key: 'hold_amount',
    dataIndex: 'hold_amount',
    width: 150,
    align: 'right' as const
  },
  {
    title: '持股比例(%)',
    key: 'hold_float_ratio',
    dataIndex: 'hold_float_ratio',
    width: 120,
    align: 'right' as const
  },
  {
    title: '持股变化(股)',
    key: 'hold_change',
    dataIndex: 'hold_change',
    width: 150,
    align: 'right' as const
  }
]

// 计算属性
const totalHoldAmount = computed(() => {
  if (!stockData.value) return 0
  return stockData.value.holders.reduce((sum, h) => sum + (h.hold_amount || 0), 0)
})

const totalHoldRatio = computed(() => {
  if (!stockData.value) return 0
  return stockData.value.holders.reduce((sum, h) => sum + (h.hold_float_ratio || 0), 0)
})

// 方法
async function fetchEndDates() {
  try {
    const response: any = await request.get(`/api/stock/${stockCode.value}/end_dates`)
    endDates.value = response.end_dates
    if (endDates.value.length > 0) {
      selectedEndDate.value = endDates.value[0]
    }
  } catch (error) {
    console.error('Failed to fetch end dates:', error)
  }
}

async function fetchStockHolders(endDate?: string) {
  loading.value = true
  try {
    const params = endDate ? { end_date: endDate } : {}
    const response: StockHolderData = await request.get(
      `/api/stock/${stockCode.value}/holders`,
      { params }
    )
    stockData.value = response
    selectedEndDate.value = response.end_date

    // 渲染图表
    await nextTick()
    renderChart()
  } catch (error: any) {
    console.error('Failed to fetch stock holders:', error)
    if (error.response?.status === 404) {
      stockData.value = null
    } else {
      message.error('加载数据失败')
    }
  } finally {
    loading.value = false
  }
}

async function refreshData() {
  await Promise.all([fetchEndDates(), fetchStockHolders(selectedEndDate.value)])
  message.success('数据已刷新')
}

function handleEndDateChange(value: string) {
  fetchStockHolders(value)
}

function renderChart() {
  if (!chartRef.value || !stockData.value) return

  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }

  const chartData = stockData.value.holders
    .filter((h) => h.hold_float_ratio && h.hold_float_ratio > 0)
    .map((h) => ({
      name: h.holder_name,
      value: h.hold_float_ratio
    }))

  // 添加其他股东
  const othersRatio = 100 - totalHoldRatio.value
  if (othersRatio > 0) {
    chartData.push({
      name: '其他股东',
      value: othersRatio
    })
  }

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}%'
    },
    legend: {
      type: 'scroll',
      orient: 'vertical',
      right: 10,
      top: 20,
      bottom: 20,
      formatter: (name: string) => {
        const maxLength = 15
        return name.length > maxLength ? name.substring(0, maxLength) + '...' : name
      }
    },
    series: [
      {
        name: '持股比例',
        type: 'pie',
        radius: ['40%', '70%'],
        center: ['40%', '50%'],
        avoidLabelOverlap: false,
        itemStyle: {
          borderRadius: 10,
          borderColor: '#fff',
          borderWidth: 2
        },
        label: {
          show: false,
          position: 'center'
        },
        emphasis: {
          label: {
            show: true,
            fontSize: 16,
            fontWeight: 'bold',
            formatter: '{b}\n{c}%'
          }
        },
        labelLine: {
          show: false
        },
        data: chartData
      }
    ]
  }

  chartInstance.setOption(option)
}

function formatNumber(num: number | null | undefined): string {
  if (num === null || num === undefined) return '-'
  return num.toLocaleString('zh-CN')
}

function formatChange(change: number | null | undefined): string {
  if (change === null || change === undefined) return '-'
  if (change === 0) return '0'
  const prefix = change > 0 ? '+' : ''
  return prefix + formatNumber(change)
}

function formatDate(dateStr: string): string {
  return dateStr
}

function getHolderTypeColor(type: string | null): string {
  if (!type) return 'default'
  const colorMap: Record<string, string> = {
    基金: 'blue',
    保险: 'green',
    券商: 'orange',
    社保: 'red',
    QFII: 'purple',
    信托: 'cyan',
    银行: 'geekblue'
  }
  for (const [key, color] of Object.entries(colorMap)) {
    if (type.includes(key)) return color
  }
  return 'default'
}

function goHome() {
  router.push('/')
}

function goToHolder(holderName: string) {
  router.push(`/holder/${encodeURIComponent(holderName)}`)
}

// 监听路由变化
watch(
  () => route.params.code,
  async (newCode) => {
    if (newCode) {
      await fetchEndDates()
      await fetchStockHolders()
    }
  }
)

// 生命周期
onMounted(async () => {
  if (stockCode.value) {
    await fetchEndDates()
    await fetchStockHolders()
  }

  // 响应式调整图表大小
  window.addEventListener('resize', () => {
    chartInstance?.resize()
  })
})
</script>

<style scoped>
.stock-view {
  padding: 24px;
  min-height: calc(100vh - 64px);
}

.empty-state,
.loading-container,
.error-state {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.stock-detail {
  max-width: 1400px;
  margin: 0 auto;
}

.stock-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding: 24px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.stock-title {
  margin: 0;
  font-size: 28px;
  font-weight: 600;
  color: #262626;
  display: flex;
  align-items: center;
  gap: 8px;
}

.stats-cards {
  margin-bottom: 24px;
}

.stats-cards .ant-card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.content-section {
  margin-bottom: 24px;
}

.content-section .ant-card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 100%;
}

.chart-container {
  height: 400px;
  width: 100%;
}

.change-positive {
  color: #cf1322;
  font-weight: 500;
}

.change-negative {
  color: #3f8600;
  font-weight: 500;
}

.change-neutral {
  color: #8c8c8c;
}

@media (max-width: 768px) {
  .stock-view {
    padding: 16px;
  }

  .stock-header {
    flex-direction: column;
    gap: 16px;
    align-items: flex-start;
  }

  .header-right {
    width: 100%;
  }

  .header-right .ant-space {
    width: 100%;
    flex-wrap: wrap;
  }

  .stock-title {
    font-size: 22px;
  }

  .chart-container {
    height: 300px;
  }
}
</style>

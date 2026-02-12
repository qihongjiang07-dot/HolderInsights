<template>
  <div class="holder-view">
    <!-- 无股东名称时的提示 -->
    <div v-if="!holderName" class="empty-state">
      <a-empty description="请从首页搜索并选择股东">
        <a-button type="primary" @click="goHome">返回首页</a-button>
      </a-empty>
    </div>

    <!-- 加载状态 -->
    <div v-else-if="loading" class="loading-container">
      <a-spin size="large" tip="加载中..." />
    </div>

    <!-- 股东详情 -->
    <div v-else-if="holderData" class="holder-detail">
      <!-- 头部信息 -->
      <div class="holder-header">
        <div class="header-left">
          <h1 class="holder-title">
            <TeamOutlined />
            {{ holderName }}
          </h1>
          <a-tag v-if="holderData.holder_type" :color="getHolderTypeColor(holderData.holder_type)">
            {{ holderData.holder_type }}
          </a-tag>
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
              title="持仓股票数"
              :value="holderData.total_positions"
              suffix="只"
              :value-style="{ color: '#1890ff' }"
            >
              <template #prefix>
                <StockOutlined />
              </template>
            </a-statistic>
          </a-card>
        </a-col>
        <a-col :xs="24" :sm="8">
          <a-card>
            <a-statistic
              title="总持股数"
              :value="holderData.total_hold_amount"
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
              title="持仓市值"
              value="-"
              suffix="亿"
              :value-style="{ color: '#faad14' }"
            >
              <template #prefix>
                <DollarOutlined />
              </template>
            </a-statistic>
          </a-card>
        </a-col>
      </a-row>

      <!-- 持仓列表 -->
      <a-card title="持仓明细" class="position-card">
        <a-table
          :columns="columns"
          :data-source="holderData.positions"
          :pagination="pagination"
          :scroll="{ x: 800 }"
          size="middle"
          @change="handleTableChange"
        >
          <template #bodyCell="{ column, record, index }">
            <template v-if="column.key === 'index'">
              {{ (pagination.current - 1) * pagination.pageSize + index + 1 }}
            </template>
            <template v-else-if="column.key === 'ts_code'">
              <a @click="goToStock(record.ts_code)">
                {{ record.ts_code }}
              </a>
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

      <!-- 持仓变化趋势图表 -->
      <a-card title="持仓变化趋势" class="chart-card">
        <div ref="chartRef" class="chart-container"></div>
      </a-card>
    </div>

    <!-- 错误状态 -->
    <div v-else class="error-state">
      <a-result status="warning" title="未找到数据">
        <template #subTitle>
          股东 "{{ holderName }}" 暂无持仓数据，请检查名称是否正确或稍后再试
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
  TeamOutlined,
  StockOutlined,
  RiseOutlined,
  DollarOutlined,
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
interface Position {
  ts_code: string
  end_date: string
  hold_amount: number | null
  hold_float_ratio: number | null
  hold_change: number | null
}

interface HolderData {
  holder_name: string
  holder_type: string | null
  positions: Position[]
  total_positions: number
  total_hold_amount: number | null
}

// 响应式数据
const holderName = computed(() => decodeURIComponent(route.params.name as string))
const loading = ref(false)
const holderData = ref<HolderData | null>(null)
const endDates = ref<string[]>([])
const selectedEndDate = ref<string>('')
const chartRef = ref<HTMLElement>()
let chartInstance: ECharts | null = null

// 分页配置
const pagination = ref({
  current: 1,
  pageSize: 10,
  total: 0,
  showSizeChanger: true,
  showQuickJumper: true,
  showTotal: (total: number) => `共 ${total} 只股票`
})

// 表格列定义
const columns = [
  {
    title: '序号',
    key: 'index',
    width: 70,
    align: 'center' as const
  },
  {
    title: '股票代码',
    key: 'ts_code',
    dataIndex: 'ts_code',
    width: 150
  },
  {
    title: '持股数量(股)',
    key: 'hold_amount',
    dataIndex: 'hold_amount',
    width: 150,
    align: 'right' as const,
    sorter: (a: Position, b: Position) => (a.hold_amount || 0) - (b.hold_amount || 0)
  },
  {
    title: '持股比例(%)',
    key: 'hold_float_ratio',
    dataIndex: 'hold_float_ratio',
    width: 120,
    align: 'right' as const,
    sorter: (a: Position, b: Position) =>
      (a.hold_float_ratio || 0) - (b.hold_float_ratio || 0)
  },
  {
    title: '持股变化(股)',
    key: 'hold_change',
    dataIndex: 'hold_change',
    width: 150,
    align: 'right' as const
  }
]

// 方法
async function fetchEndDates() {
  try {
    const response: any = await request.get(
      `/api/holder/${encodeURIComponent(holderName.value)}/end_dates`
    )
    endDates.value = response.end_dates
    if (endDates.value.length > 0) {
      selectedEndDate.value = endDates.value[0]
    }
  } catch (error) {
    console.error('Failed to fetch end dates:', error)
  }
}

async function fetchHolderPositions(endDate?: string) {
  loading.value = true
  try {
    const params = endDate ? { end_date: endDate } : {}
    const response: HolderData = await request.get(
      `/api/holder/${encodeURIComponent(holderName.value)}/positions`,
      { params }
    )
    holderData.value = response
    pagination.value.total = response.total_positions

    // 渲染图表
    await nextTick()
    renderChart()
  } catch (error: any) {
    console.error('Failed to fetch holder positions:', error)
    if (error.response?.status === 404) {
      holderData.value = null
    } else {
      message.error('加载数据失败')
    }
  } finally {
    loading.value = false
  }
}

async function refreshData() {
  await Promise.all([fetchEndDates(), fetchHolderPositions(selectedEndDate.value)])
  message.success('数据已刷新')
}

function handleEndDateChange(value: string) {
  fetchHolderPositions(value)
}

function handleTableChange(paginationConfig: any) {
  pagination.value.current = paginationConfig.current
  pagination.value.pageSize = paginationConfig.pageSize
}

function renderChart() {
  if (!chartRef.value || !holderData.value) return

  if (!chartInstance) {
    chartInstance = echarts.init(chartRef.value)
  }

  // 准备图表数据（取前10只持仓最多的股票）
  const top10 = [...holderData.value.positions]
    .sort((a, b) => (b.hold_amount || 0) - (a.hold_amount || 0))
    .slice(0, 10)

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params: any) => {
        const item = params[0]
        return `${item.name}<br/>持股数量: ${formatNumber(item.value)} 股`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'value',
      name: '持股数量(股)',
      axisLabel: {
        formatter: (value: number) => {
          if (value >= 100000000) return (value / 100000000).toFixed(1) + '亿'
          if (value >= 10000) return (value / 10000).toFixed(1) + '万'
          return value.toString()
        }
      }
    },
    yAxis: {
      type: 'category',
      data: top10.map((p) => p.ts_code),
      inverse: true
    },
    series: [
      {
        name: '持股数量',
        type: 'bar',
        data: top10.map((p) => p.hold_amount || 0),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#83bff6' },
            { offset: 1, color: '#188df0' }
          ])
        },
        barWidth: '60%'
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

function goToStock(tsCode: string) {
  router.push(`/stock/${tsCode}`)
}

// 监听路由变化
watch(
  () => route.params.name,
  async (newName) => {
    if (newName) {
      await fetchEndDates()
      await fetchHolderPositions()
    }
  }
)

// 生命周期
onMounted(async () => {
  if (holderName.value) {
    await fetchEndDates()
    await fetchHolderPositions()
  }

  // 响应式调整图表大小
  window.addEventListener('resize', () => {
    chartInstance?.resize()
  })
})
</script>

<style scoped>
.holder-view {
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

.holder-detail {
  max-width: 1400px;
  margin: 0 auto;
}

.holder-header {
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

.holder-title {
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

.position-card,
.chart-card {
  margin-bottom: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.chart-container {
  height: 500px;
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
  .holder-view {
    padding: 16px;
  }

  .holder-header {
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

  .holder-title {
    font-size: 22px;
  }

  .chart-container {
    height: 400px;
  }
}
</style>

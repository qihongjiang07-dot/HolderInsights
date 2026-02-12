<template>
  <div class="analysis-view">
    <div class="page-header">
      <h1 class="page-title">
        <BarChartOutlined />
        统计分析
      </h1>
      <p class="page-subtitle">按股东类型、报告期等维度进行数据分析</p>
    </div>

    <!-- 筛选条件 -->
    <a-card class="filter-card">
      <a-form layout="inline">
        <a-form-item label="报告期">
          <a-date-picker
            v-model:value="selectedDate"
            picker="quarter"
            placeholder="选择季度"
            style="width: 200px"
            @change="handleDateChange"
          />
        </a-form-item>
        <a-form-item label="股东类型">
          <a-select
            v-model:value="selectedHolderType"
            placeholder="选择股东类型"
            style="width: 200px"
            @change="handleTypeChange"
          >
            <a-select-option value="all">全部</a-select-option>
            <a-select-option value="基金">基金</a-select-option>
            <a-select-option value="保险">保险</a-select-option>
            <a-select-option value="券商">券商</a-select-option>
            <a-select-option value="社保">社保</a-select-option>
            <a-select-option value="QFII">QFII</a-select-option>
            <a-select-option value="信托">信托</a-select-option>
          </a-select>
        </a-form-item>
        <a-form-item>
          <a-button type="primary" :icon="h(SearchOutlined)" @click="loadAnalysisData">
            查询
          </a-button>
        </a-form-item>
      </a-form>
    </a-card>

    <!-- 统计卡片 -->
    <a-row :gutter="16" class="stats-row">
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card>
          <a-statistic
            title="股东总数"
            :value="stats.totalHolders"
            suffix="位"
            :value-style="{ color: '#1890ff' }"
          >
            <template #prefix>
              <TeamOutlined />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card>
          <a-statistic
            title="持股股票数"
            :value="stats.totalStocks"
            suffix="只"
            :value-style="{ color: '#52c41a' }"
          >
            <template #prefix>
              <StockOutlined />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card>
          <a-statistic
            title="总持股数"
            :value="stats.totalAmount"
            suffix="股"
            :value-style="{ color: '#faad14' }"
          >
            <template #prefix>
              <RiseOutlined />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
      <a-col :xs="24" :sm="12" :lg="6">
        <a-card>
          <a-statistic
            title="平均持股比例"
            :value="stats.avgRatio"
            suffix="%"
            :precision="2"
            :value-style="{ color: '#f5222d' }"
          >
            <template #prefix>
              <PercentageOutlined />
            </template>
          </a-statistic>
        </a-card>
      </a-col>
    </a-row>

    <!-- 图表展示 -->
    <a-row :gutter="16" class="charts-row">
      <!-- 股东类型分布 -->
      <a-col :xs="24" :lg="12">
        <a-card title="股东类型分布" :bordered="false">
          <div ref="holderTypePieRef" class="chart-container"></div>
        </a-card>
      </a-col>

      <!-- 持股数量分布 -->
      <a-col :xs="24" :lg="12">
        <a-card title="持股数量TOP10" :bordered="false">
          <div ref="topHoldersBarRef" class="chart-container"></div>
        </a-card>
      </a-col>
    </a-row>

    <a-row :gutter="16" class="charts-row">
      <!-- 持股变化趋势 -->
      <a-col :xs="24">
        <a-card title="持股变化趋势" :bordered="false">
          <div ref="trendLineRef" class="chart-container-large"></div>
        </a-card>
      </a-col>
    </a-row>

    <!-- 功能说明 -->
    <a-card title="功能说明" class="info-card">
      <a-alert
        message="数据说明"
        description="本页面提供股东持股的统计分析功能。由于当前数据库尚未完全初始化，部分统计数据可能为模拟数据。待ETL任务完成数据拉取后，所有统计数据将基于真实数据展示。"
        type="info"
        show-icon
      />
      <div class="features-list">
        <h3>支持的分析维度：</h3>
        <ul>
          <li>按股东类型分组统计（基金、保险、券商、社保等）</li>
          <li>按报告期进行时间序列分析</li>
          <li>持股数量和持股比例的分布分析</li>
          <li>股东持仓变化趋势追踪</li>
          <li>机构投资者行为分析</li>
        </ul>
      </div>
    </a-card>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, h } from 'vue'
import { message } from 'ant-design-vue'
import {
  BarChartOutlined,
  TeamOutlined,
  StockOutlined,
  RiseOutlined,
  PercentageOutlined,
  SearchOutlined
} from '@ant-design/icons-vue'
import * as echarts from 'echarts'
import type { ECharts } from 'echarts'
import type { Dayjs } from 'dayjs'

// 图表引用
const holderTypePieRef = ref<HTMLElement>()
const topHoldersBarRef = ref<HTMLElement>()
const trendLineRef = ref<HTMLElement>()

let holderTypePieChart: ECharts | null = null
let topHoldersBarChart: ECharts | null = null
let trendLineChart: ECharts | null = null

// 筛选条件
const selectedDate = ref<Dayjs>()
const selectedHolderType = ref<string>('all')

// 统计数据
const stats = ref({
  totalHolders: 0,
  totalStocks: 0,
  totalAmount: 0,
  avgRatio: 0
})

// 方法
function handleDateChange() {
  console.log('Date changed:', selectedDate.value)
}

function handleTypeChange() {
  console.log('Type changed:', selectedHolderType.value)
}

async function loadAnalysisData() {
  // TODO: 调用后端API获取分析数据
  message.info('该功能需要等待数据库完成初始化后才能使用')

  // 模拟数据
  stats.value = {
    totalHolders: 1250,
    totalStocks: 3800,
    totalAmount: 1500000000,
    avgRatio: 3.25
  }

  renderCharts()
}

function renderCharts() {
  renderHolderTypePie()
  renderTopHoldersBar()
  renderTrendLine()
}

function renderHolderTypePie() {
  if (!holderTypePieRef.value) return

  if (!holderTypePieChart) {
    holderTypePieChart = echarts.init(holderTypePieRef.value)
  }

  // 模拟数据
  const data = [
    { name: '基金', value: 450 },
    { name: '保险', value: 280 },
    { name: '券商', value: 180 },
    { name: '社保', value: 120 },
    { name: 'QFII', value: 90 },
    { name: '信托', value: 80 },
    { name: '其他', value: 50 }
  ]

  const option = {
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c} ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: 10,
      top: 'center'
    },
    series: [
      {
        name: '股东类型',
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
            fontWeight: 'bold'
          }
        },
        labelLine: {
          show: false
        },
        data: data
      }
    ]
  }

  holderTypePieChart.setOption(option)
}

function renderTopHoldersBar() {
  if (!topHoldersBarRef.value) return

  if (!topHoldersBarChart) {
    topHoldersBarChart = echarts.init(topHoldersBarRef.value)
  }

  // 模拟数据
  const data = [
    { name: '中国人寿保险', value: 15000000000 },
    { name: '易方达基金', value: 12000000000 },
    { name: '华夏基金', value: 10000000000 },
    { name: '嘉实基金', value: 9000000000 },
    { name: '南方基金', value: 8500000000 },
    { name: '广发基金', value: 7500000000 },
    { name: '博时基金', value: 7000000000 },
    { name: '招商基金', value: 6500000000 },
    { name: '工银瑞信', value: 6000000000 },
    { name: '建信基金', value: 5500000000 }
  ]

  const option = {
    tooltip: {
      trigger: 'axis',
      axisPointer: {
        type: 'shadow'
      },
      formatter: (params: any) => {
        const item = params[0]
        const value = item.value
        const displayValue =
          value >= 100000000 ? (value / 100000000).toFixed(2) + '亿' : value.toLocaleString()
        return `${item.name}<br/>持股数量: ${displayValue} 股`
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
      axisLabel: {
        formatter: (value: number) => {
          if (value >= 100000000) return (value / 100000000).toFixed(0) + '亿'
          if (value >= 10000) return (value / 10000).toFixed(0) + '万'
          return value.toString()
        }
      }
    },
    yAxis: {
      type: 'category',
      data: data.map((d) => d.name),
      inverse: true,
      axisLabel: {
        formatter: (value: string) => {
          return value.length > 8 ? value.substring(0, 8) + '...' : value
        }
      }
    },
    series: [
      {
        name: '持股数量',
        type: 'bar',
        data: data.map((d) => d.value),
        itemStyle: {
          color: new echarts.graphic.LinearGradient(0, 0, 1, 0, [
            { offset: 0, color: '#667eea' },
            { offset: 1, color: '#764ba2' }
          ])
        },
        barWidth: '60%'
      }
    ]
  }

  topHoldersBarChart.setOption(option)
}

function renderTrendLine() {
  if (!trendLineRef.value) return

  if (!trendLineChart) {
    trendLineChart = echarts.init(trendLineRef.value)
  }

  // 模拟数据
  const dates = ['2024-Q1', '2024-Q2', '2024-Q3', '2024-Q4', '2025-Q1']
  const seriesData = [
    {
      name: '基金',
      data: [420, 435, 450, 445, 460]
    },
    {
      name: '保险',
      data: [250, 260, 270, 280, 285]
    },
    {
      name: '券商',
      data: [160, 170, 175, 180, 182]
    },
    {
      name: '社保',
      data: [110, 115, 118, 120, 122]
    }
  ]

  const option = {
    tooltip: {
      trigger: 'axis'
    },
    legend: {
      data: seriesData.map((s) => s.name),
      top: 10
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: dates
    },
    yAxis: {
      type: 'value',
      name: '股东数量'
    },
    series: seriesData.map((s) => ({
      name: s.name,
      type: 'line',
      smooth: true,
      data: s.data,
      emphasis: {
        focus: 'series'
      }
    }))
  }

  trendLineChart.setOption(option)
}

// 生命周期
onMounted(() => {
  // 初始化模拟数据
  loadAnalysisData()

  // 响应式调整图表大小
  window.addEventListener('resize', () => {
    holderTypePieChart?.resize()
    topHoldersBarChart?.resize()
    trendLineChart?.resize()
  })
})
</script>

<style scoped>
.analysis-view {
  padding: 24px;
  min-height: calc(100vh - 64px);
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 24px;
}

.page-title {
  font-size: 32px;
  font-weight: 600;
  color: #262626;
  margin: 0 0 8px 0;
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-subtitle {
  font-size: 16px;
  color: #8c8c8c;
  margin: 0;
}

.filter-card {
  margin-bottom: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.stats-row {
  margin-bottom: 24px;
}

.stats-row .ant-card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 100%;
}

.charts-row {
  margin-bottom: 24px;
}

.charts-row .ant-card {
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  height: 100%;
}

.chart-container {
  height: 350px;
  width: 100%;
}

.chart-container-large {
  height: 400px;
  width: 100%;
}

.info-card {
  margin-bottom: 24px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.features-list {
  margin-top: 16px;
}

.features-list h3 {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 12px;
  color: #262626;
}

.features-list ul {
  margin: 0;
  padding-left: 24px;
}

.features-list li {
  margin-bottom: 8px;
  color: #595959;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .analysis-view {
    padding: 16px;
  }

  .page-title {
    font-size: 24px;
  }

  .page-subtitle {
    font-size: 14px;
  }

  .chart-container {
    height: 300px;
  }

  .chart-container-large {
    height: 300px;
  }
}
</style>

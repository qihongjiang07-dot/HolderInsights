/**
 * TypeScript 类型定义
 */

// ===== 股东相关 =====

/**
 * 股东信息
 */
export interface Holder {
  holder_name: string
  holder_type?: string
  hold_amount?: number
  hold_float_ratio?: number
  hold_change?: number
  end_date: string
}

/**
 * 个股股东列表响应
 */
export interface StockHolderResponse {
  ts_code: string
  end_date: string
  holders: Holder[]
  total_count: number
}

/**
 * 股东持仓信息
 */
export interface HolderPosition {
  ts_code: string
  end_date: string
  hold_amount?: number
  hold_float_ratio?: number
  hold_change?: number
}

/**
 * 股东详情响应
 */
export interface HolderDetailResponse {
  holder_name: string
  holder_type?: string
  positions: HolderPosition[]
  total_positions: number
  total_hold_amount?: number
}

// ===== 股东类型 =====

/**
 * 股东类型字典
 */
export interface HolderType {
  type_code: string
  type_name: string
  type_name_en: string
  description?: string
  sort_order: number
}

// ===== 搜索相关 =====

/**
 * 搜索类型
 */
export type SearchType = 'stock' | 'holder'

/**
 * 搜索结果项
 */
export interface SearchResult {
  key: string
  label: string
  type: SearchType
  extra?: Record<string, unknown>
}

// ===== API 响应 =====

/**
 * 通用 API 响应
 */
export interface ApiResponse<T = unknown> {
  code: number
  message: string
  data: T
}

/**
 * 分页参数
 */
export interface PaginationParams {
  page: number
  page_size: number
}

/**
 * 分页响应
 */
export interface PaginationResponse<T = unknown> {
  items: T[]
  total: number
  page: number
  page_size: number
  total_pages: number
}

// ===== 表格列定义 =====

/**
 * Ant Design Vue 表格列定义
 */
export interface TableColumn {
  title: string
  dataIndex: string
  key: string
  width?: number
  align?: 'left' | 'center' | 'right'
  fixed?: 'left' | 'right'
  sorter?: boolean
  customRender?: (params: { text: unknown; record: unknown; index: number }) => unknown
}

// ===== 本地存储相关 =====

/**
 * 收藏的股票
 */
export interface FavoriteStock {
  ts_code: string
  name: string
  added_at: string
}

/**
 * 收藏的股东
 */
export interface FavoriteHolder {
  holder_name: string
  holder_type?: string
  added_at: string
}

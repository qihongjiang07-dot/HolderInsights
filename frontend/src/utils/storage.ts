/**
 * localStorage 封装
 */

const STORAGE_PREFIX = 'holder_insights_'

/**
 * 存储键名
 */
export enum StorageKey {
  FAVORITE_STOCKS = 'favorite_stocks',
  FAVORITE_HOLDERS = 'favorite_holders',
  RECENT_SEARCHES = 'recent_searches',
  USER_SETTINGS = 'user_settings'
}

/**
 * 获取完整的存储键名
 */
function getKey(key: string): string {
  return `${STORAGE_PREFIX}${key}`
}

/**
 * 存储数据
 */
export function setItem<T>(key: StorageKey, value: T): void {
  try {
    const serialized = JSON.stringify(value)
    localStorage.setItem(getKey(key), serialized)
  } catch (error) {
    console.error('Failed to save to localStorage:', error)
  }
}

/**
 * 获取数据
 */
export function getItem<T>(key: StorageKey, defaultValue?: T): T | null {
  try {
    const item = localStorage.getItem(getKey(key))
    if (item === null) {
      return defaultValue ?? null
    }
    return JSON.parse(item) as T
  } catch (error) {
    console.error('Failed to load from localStorage:', error)
    return defaultValue ?? null
  }
}

/**
 * 删除数据
 */
export function removeItem(key: StorageKey): void {
  try {
    localStorage.removeItem(getKey(key))
  } catch (error) {
    console.error('Failed to remove from localStorage:', error)
  }
}

/**
 * 清空所有数据
 */
export function clear(): void {
  try {
    const keys = Object.keys(localStorage)
    keys.forEach((key) => {
      if (key.startsWith(STORAGE_PREFIX)) {
        localStorage.removeItem(key)
      }
    })
  } catch (error) {
    console.error('Failed to clear localStorage:', error)
  }
}

/**
 * 检查键是否存在
 */
export function hasItem(key: StorageKey): boolean {
  return localStorage.getItem(getKey(key)) !== null
}

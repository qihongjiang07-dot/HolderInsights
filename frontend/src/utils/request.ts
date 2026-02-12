import axios from 'axios'
import type { AxiosInstance, AxiosResponse, AxiosError, InternalAxiosRequestConfig } from 'axios'
import { message } from 'ant-design-vue'

/**
 * 创建 Axios 实例
 */
const request: AxiosInstance = axios.create({
  baseURL: '/holder-api',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

/**
 * 请求拦截器
 */
request.interceptors.request.use(
  (config: InternalAxiosRequestConfig) => {
    // 可在此添加 token 等
    return config
  },
  (error: AxiosError) => {
    console.error('Request Error:', error)
    message.error('请求失败')
    return Promise.reject(error)
  }
)

/**
 * 响应拦截器
 */
request.interceptors.response.use(
  (response: AxiosResponse) => {
    // 直接返回 data 字段
    return response.data
  },
  (error: AxiosError) => {
    console.error('Response Error:', error)

    // 统一错误处理
    if (error.response) {
      const status = error.response.status
      switch (status) {
        case 400:
          message.error('请求参数错误')
          break
        case 401:
          message.error('未授权,请先登录')
          break
        case 403:
          message.error('没有权限访问')
          break
        case 404:
          message.error('请求的资源不存在')
          break
        case 500:
          message.error('服务器错误')
          break
        default:
          message.error(`请求失败 (${status})`)
      }
    } else if (error.request) {
      message.error('网络连接失败,请检查网络')
    } else {
      message.error('请求失败')
    }

    return Promise.reject(error)
  }
)

export default request

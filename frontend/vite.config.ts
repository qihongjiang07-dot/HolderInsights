import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { resolve } from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  base: '/holder/',  // 子路径部署
  resolve: {
    alias: {
      '@': resolve(__dirname, 'src')
    }
  },
  server: {
    host: '0.0.0.0',
    port: 5174,  // 避免与 TechChartPro 冲突(5173)
    proxy: {
      '/holder-api': {
        target: 'http://100.84.99.3:3705',
        changeOrigin: true,
        rewrite: (path) => path.replace(/^\/holder-api/, '')
      }
    }
  },
  build: {
    outDir: 'dist',
    assetsDir: 'assets',
    sourcemap: false,
    rollupOptions: {
      output: {
        manualChunks: {
          'vue-vendor': ['vue', 'vue-router', 'pinia'],
          'ant-design': ['ant-design-vue'],
          'echarts': ['echarts']
        }
      }
    }
  }
})

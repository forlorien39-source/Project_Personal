import axios from 'axios'
import { ElMessage } from 'element-plus'
import router from '../router'

// 创建 axios 实例
const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器
request.interceptors.request.use(
  config => {
    console.log('发送请求:', config.url, config)
    const token = localStorage.getItem('token')
    if (token) {
      config.headers['Authorization'] = `Bearer ${token}`
      console.log('已添加 Token:', token.substring(0, 20) + '...')
    } else {
      console.warn('未找到 Token')
    }
    // 如果是FormData，不设置Content-Type，让浏览器自动设置（包含boundary）
    if (config.data instanceof FormData) {
      delete config.headers['Content-Type']
    }
    return config
  },
  error => {
    console.error('请求错误:', error)
    return Promise.reject(error)
  }
)

// 响应拦截器
request.interceptors.response.use(
  response => {
    console.log('收到响应:', response)
    const res = response.data
    
    // 根据返回的状态码做相应处理
    if (res.code === 200) {
      return res
    } else if (res.code === 401) {
      ElMessage.error('未授权，请重新登录')
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      router.push('/login')
      return Promise.reject(new Error(res.message || '未授权'))
    } else {
      ElMessage.error(res.message || '请求失败')
      return Promise.reject(new Error(res.message || '请求失败'))
    }
  },
  error => {
    console.error('响应错误:', error)
    console.error('错误详情:', {
      message: error.message,
      response: error.response,
      request: error.request,
      config: error.config
    })
    
    if (error.response) {
      console.log('错误响应数据:', error.response.data)
      console.log('错误响应状态:', error.response.status)
      
      if (error.response.status === 401) {
        ElMessage.error('登录已过期，请重新登录')
        localStorage.removeItem('token')
        localStorage.removeItem('user')
        router.push('/login')
      } else if (error.response.status === 400) {
        // 处理验证错误
        const data = error.response.data
        let errorMsg = '请求失败'
        
        if (typeof data === 'string') {
          errorMsg = data
        } else if (data.message) {
          errorMsg = data.message
        } else if (data.detail) {
          errorMsg = data.detail
        } else if (data.non_field_errors && data.non_field_errors.length > 0) {
          errorMsg = data.non_field_errors[0]
        } else {
          // 遍历所有字段，找到错误信息
          for (let key in data) {
            if (Array.isArray(data[key]) && data[key].length > 0) {
              errorMsg = data[key][0]
              break
            } else if (typeof data[key] === 'string') {
              errorMsg = data[key]
              break
            }
          }
        }
        
        ElMessage.error(errorMsg)
      } else if (error.response.status === 500) {
        const data = error.response.data
        const errorMsg = (data && data.message) || '服务器内部错误'
        console.error('500 错误详情:', data)
        ElMessage.error(errorMsg)
      } else {
        const data = error.response.data
        const errorMsg = (data && data.message) || '服务器错误'
        ElMessage.error(errorMsg)
      }
    } else if (error.request) {
      console.error('请求已发出但未收到响应')
      ElMessage.error('网络连接失败，请检查后端服务是否启动')
    } else {
      console.error('请求配置错误')
      ElMessage.error('网络连接失败')
    }
    return Promise.reject(error)
  }
)

export default request

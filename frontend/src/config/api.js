// API配置文件
// 后端API基础地址
export const API_BASE_URL = 'http://192.168.10.32:8000'

// API端点配置
export const API_ENDPOINTS = {
  // 认证相关
  LOGIN: '/api/login',
  REGISTER: '/api/register',
  
  // 文档相关
  UPLOAD_DOCUMENT: '/api/documents',
  SELECT_DOCUMENTS: '/api/documents',
  DELETE_DOCUMENT: '/api/documents',
  UPDATE_DOCUMENT: '/api/documents',
  UPDATE_CLASSIFICATION: '/api/documents',
  SEARCH_DOCUMENTS: '/api/search_documents',
  DOWNLOAD: '/api/documents/download',
  VERIFY_ACCESS: '/api/documents/verify-access',
  // 密钥固定在后端，前端不再暴露获取/更新/重置密钥的接口
  
  // 状态相关
  PROCESS_STATUS: '/api/documents',
  
  // 历史记录相关
  HISTORY: '/api/history',
  HISTORY_DOWNLOAD: '/api/history/download',
  
  // 评论相关
  COMMENTS: '/api/comments',
  COMMENT: '/api/comments',
  COMMENT_SUGGESTION: '/api/comments/suggestion',
  COMMENT_COMPARISON: '/api/documents', // 新增：评论数与平均值比较
  
  // 标准流程相关
  STANDARDS_PROGRESS: '/api/standards',
  STANDARDS_STAGE: '/api/standards',
  STANDARDS_STAGE_DETAILS: '/api/standards',
  
  // 用户管理相关
  GET_USERS: '/api/admin/users',
  CREATE_USER: '/api/admin/users',
  UPDATE_USER: '/api/admin/users',
  DELETE_USER: '/api/admin/users'
}

// Token过期时间（15分钟 = 900000毫秒）
const TOKEN_EXPIRE_TIME = 15 * 60 * 1000

// 获取认证token的辅助函数
export const getAuthToken = () => {
  return localStorage.getItem('authToken')
}

// 获取token保存时间
export const getTokenSaveTime = () => {
  const saveTime = localStorage.getItem('authTokenSaveTime')
  return saveTime ? parseInt(saveTime) : null
}

// 检查token是否过期
export const isTokenExpired = () => {
  const saveTime = getTokenSaveTime()
  if (!saveTime) return true
  
  const currentTime = Date.now()
  const elapsedTime = currentTime - saveTime
  
  return elapsedTime >= TOKEN_EXPIRE_TIME
}

// 保存token并记录时间
export const saveToken = (token) => {
  localStorage.setItem('authToken', token)
  localStorage.setItem('authTokenSaveTime', Date.now().toString())
}

// 清除token
export const clearToken = () => {
  localStorage.removeItem('authToken')
  localStorage.removeItem('authTokenSaveTime')
}

// 处理token过期
export const handleTokenExpired = () => {
  console.log('Token expired, clearing token and redirecting to login'); // 添加调试信息
  clearToken()
  // 跳转到登录页面
  if (typeof window !== 'undefined') {
    // 确保重定向到登录页面而不是搜索页面
    if (window.location.pathname !== '/login' && window.location.pathname !== '/register') {
      window.location.href = '/login'
    }
  }
}

// 构建完整API URL的辅助函数
export const buildApiUrl = (endpoint, params = {}) => {
  const url = new URL(`${API_BASE_URL}${endpoint}`)
  
  // 添加查询参数
  Object.keys(params).forEach(key => {
    if (params[key] !== undefined && params[key] !== null) {
      url.searchParams.append(key, params[key])
    }
  })
  
  return url.toString()
}

// 创建带认证头的fetch请求
export const authenticatedFetch = async (url, options = {}) => {
  // 检查token是否过期
  if (isTokenExpired()) {
    handleTokenExpired()
    throw new Error('Token expired')
  }
  
  const token = getAuthToken()
  const headers = {
    ...options.headers
  }
  
  // 只有在没有Content-Type且不是FormData时才设置默认的application/json
  if (!headers['Content-Type'] && !(options.body instanceof FormData)) {
    headers['Content-Type'] = 'application/json'
  }
  
  // 如果是FormData，确保不设置Content-Type，让浏览器自动处理
  if (options.body instanceof FormData) {
    delete headers['Content-Type']
  }
  
  if (token) {
    headers.token = token
  }
  
  try {
    const response = await fetch(url, {
      ...options,
      headers
    })
    
    // 检查响应状态
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`)
    }
    
    // 如果设置了skipJsonParse选项，直接返回response（用于下载文件等）
    if (options.skipJsonParse) {
      return response
    }
    
    // 克隆response以便多次读取
    const responseClone = response.clone()
    const data = await response.json()
    
    // 如果后端返回token过期或无效错误
    if (data.code === 401 || data.message === '无效的认证令牌' || data.message === '缺少认证令牌') {
      handleTokenExpired()
      throw new Error('Token expired or invalid')
    }
    
    return responseClone
  } catch (error) {
    // 如果是网络错误或其他错误，也检查token是否过期
    if (isTokenExpired()) {
      handleTokenExpired()
    }
    throw error
  }
}

// 定期检查token过期（每15分钟检查一次）
export const startTokenExpirationCheck = () => {
  if (typeof window === 'undefined') return
  
  // 每15分钟检查一次token是否过期
  setInterval(() => {
    if (isTokenExpired()) {
      handleTokenExpired()
    }
  }, 15 * 60 * 1000) // 15分钟检查一次
} 
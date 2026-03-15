import { getAuthToken, isTokenExpired, handleTokenExpired } from '../config/api.js'
import { clearUserInfo } from '../stores/user.js'

/**
 * 检查用户是否已认证
 * @returns {boolean} 是否已认证
 */
export function isAuthenticated() {
  const token = getAuthToken()
  return token && !isTokenExpired()
}

/**
 * 获取当前用户信息
 * @returns {Object|null} 用户信息对象或null
 */
export function getCurrentUser() {
  const userInfoStr = localStorage.getItem('userInfo')
  if (!userInfoStr) return null
  
  try {
    return JSON.parse(userInfoStr)
  } catch (error) {
    console.error('解析用户信息失败:', error)
    return null
  }
}

/**
 * 检查用户是否有指定权限
 * @param {string} requiredRole 所需角色 ('user' 或 'admin')
 * @returns {boolean} 是否有权限
 */
export function hasPermission(requiredRole) {
  if (!isAuthenticated()) return false
  
  const user = getCurrentUser()
  if (!user) return false
  
  // 管理员拥有所有权限
  if (user.role === 'admin') return true
  
  // 检查具体权限
  return user.role === requiredRole
}

/**
 * 用户登出
 */
export function logout() {
  clearUserInfo()
  handleTokenExpired()
}

/**
 * 刷新用户信息
 * 从localStorage重新加载用户信息
 */
export async function refreshUserInfo() {
  const userInfoStr = localStorage.getItem('userInfo')
  if (userInfoStr) {
    try {
      const userInfo = JSON.parse(userInfoStr)
      // 这里可以添加从后端获取最新用户信息的逻辑
      return userInfo
    } catch (error) {
      console.error('刷新用户信息失败:', error)
      return null
    }
  }
  return null
}

/**
 * 检查并刷新token
 * 在应用启动时调用
 */
export async function checkAndRefreshToken() {
  console.log('Checking token validity...'); // 添加调试信息
  
  if (isTokenExpired()) {
    console.log('Token已过期，清除用户信息')
    logout()
    return false
  }
  
  // 检查是否有用户信息
  const userInfo = getCurrentUser()
  if (!userInfo) {
    console.log('没有用户信息，清除token')
    logout()
    return false
  }
  
  console.log('Token验证通过，用户信息:', userInfo.username)
  return true
} 
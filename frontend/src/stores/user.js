import { ref } from 'vue'

export const username = ref(localStorage.getItem('username') || 'User Name')
export const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || 'null'))

export function setUsername(name) {
  username.value = name
  localStorage.setItem('username', name)
}

export function clearUsername() {
  username.value = 'User Name'
  localStorage.removeItem('username')
}

export function setUserInfo(user) {
  userInfo.value = user
  localStorage.setItem('userInfo', JSON.stringify(user))
  if (user && user.username) {
    setUsername(user.username)
  }
}

export function clearUserInfo() {
  userInfo.value = null
  localStorage.removeItem('userInfo')
  clearUsername()
}

export function getUserRole() {
  return userInfo.value?.role || 'user'
}

export function isAdmin() {
  return getUserRole() === 'admin'
} 
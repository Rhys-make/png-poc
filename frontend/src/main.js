import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import { startTokenExpirationCheck } from './config/api.js'
import { checkAndRefreshToken } from './utils/auth.js'
import './assets/loading.css'

// 启动token过期检查
startTokenExpirationCheck()

// 在应用启动时检查认证状态
checkAndRefreshToken().then(isValid => {
  console.log('Initial auth check completed, token valid:', isValid)
})

createApp(App).use(router).mount('#app')

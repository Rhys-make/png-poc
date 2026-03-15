import { createRouter, createWebHistory } from 'vue-router'

import { isAuthenticated, hasPermission } from '../utils/auth.js'

// 导入页面组件
import Login from '../views/auth/Login.vue'
import Register from '../views/auth/Register.vue'
import ContentList from '../views/content/ContentList.vue'
import Manager from '../views/auth/Manager.vue'

// 导入通用组件
import Search from '../components/common/Search.vue'
// 导入表单组件
import AddData from '../components/forms/AddData.vue'
import StandardNew from '../components/forms/StandardNew.vue'

const routes = [
  { path: '/', name: 'Login', component: Login },
  { path: '/login', name: 'LoginAlias', component: Login },
  { path: '/register', name: 'Register', component: Register },
  { 
    path: '/content', 
    name: 'ContentList', 
    component: ContentList,
    meta: { requiresAuth: true, role: 'user' }
  },
  { 
    path: '/manager', 
    name: 'Manager', 
    component: Manager,
    meta: { requiresAuth: true, role: 'admin' }
  },
  { 
    path: '/add-data', 
    name: 'AddData', 
    component: AddData,
    meta: { requiresAuth: true, role: 'user' }
  },
  { 
    path: '/standard-new', 
    name: 'StandardNewPage', 
    component: StandardNew,
    meta: { requiresAuth: true, role: 'user' }
  },
  { 
    path: '/standard', 
    name: 'StandardDetail', 
    component: StandardNew,
    meta: { requiresAuth: true, role: 'user' }
  }, // 详情页
  { 
    path: '/search', 
    name: 'Search', 
    component: Search,
    meta: { requiresAuth: true, role: 'user' }
  },

]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  console.log('Route guard - to:', to.path, 'from:', from.path); // Added for debugging
  console.log('isAuthenticated:', isAuthenticated()); // Added for debugging
  
  // 检查是否需要认证
  if (to.meta.requiresAuth) {
    // 检查是否已认证
    if (!isAuthenticated()) {
      console.log('Not authenticated, redirecting to /login'); // Added for debugging
      next('/login')
      return
    }
    
    // 检查权限
    if (to.meta.role && !hasPermission(to.meta.role)) {
      console.log('Insufficient permissions, redirecting to /content'); // Added for debugging
      next('/content') // 权限不足，重定向到内容页
      return
    }
  }
  
  // 已登录用户不能访问登录和注册页
  if (isAuthenticated() && (to.path === '/' || to.path === '/login' || to.path === '/register')) {
    console.log('Already authenticated, redirecting to /content'); // Added for debugging
    next('/content')
    return
  }
  
  // 如果是页面刷新且用户已认证，允许访问搜索页面
  if (from.path === '/' && isAuthenticated() && to.path === '/search') {
    console.log('Page refresh detected, allowing access to /search');
    next()
    return
  }
  
  console.log('Route guard - allowing navigation to:', to.path); // Added for debugging
  next()
})

export default router 
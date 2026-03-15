<script setup>
import { ref, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { username, clearUsername } from './stores/user'
import { clearToken } from './config/api.js'
import ContentList from './views/content/ContentList.vue'
import AddData from './components/forms/AddData.vue'
import Login from './views/auth/Login.vue'
import Register from './views/auth/Register.vue'
import StandardNew from './components/forms/StandardNew.vue'
// 移除未使用的Search导入
// 不再需要currentView、standardItem、handleChangeView等

const router = useRouter();
const route = useRoute();

// 计算属性：判断是否显示导航栏
const showNav = computed(() => {
  return !['/', '/login', '/register'].includes(route.path);
});

// 确认弹窗状态
const showLogoutModal = ref(false);

function showLogoutConfirm() {
  showLogoutModal.value = true;
}

function confirmLogout() {
  clearToken(); // 删除本地token
  clearUsername();
  showLogoutModal.value = false;
  router.push('/login'); // 路由跳转到登录页
}

function cancelLogout() {
  showLogoutModal.value = false;
}

function goToHome() {
  router.push('/content');
}
</script>

<template>
  <div class="layout-container">
    <div class="main-content">
      <!-- 只在非登录/注册页面显示导航栏 -->
      <nav v-if="showNav" class="main-nav">
        <div class="nav-btn-group">
          <div class="brand-banner" @click="goToHome">
            <div class="brand-logo-img brand-logo-nisit" aria-label="PNG NISIT" />
            <div class="brand-text">Digital Platform</div>
          </div>
        </div>
        <div class="nav-right">
          <div class="user-info">
            <img class="user-avatar" src="https://upload.wikimedia.org/wikipedia/commons/e/e3/Flag_of_Papua_New_Guinea.svg" alt="avatar" />
            <span class="user-name">{{ username }}</span>
          </div>
          <button class="logout-btn" @click="showLogoutConfirm">Log Out</button>
        </div>
      </nav>
      
             <!-- 登出确认弹窗 -->
       <div v-if="showLogoutModal" class="logout-modal-overlay" @click="cancelLogout">
         <div class="logout-modal" @click.stop>
           <div class="logout-content">
             <div class="logout-icon">🚪</div>
             <h2 class="logout-title">Confirm Logout</h2>
             <p class="logout-message">Are you sure you want to log out of your account?</p>
             <div class="logout-buttons">
               <button class="logout-confirm-btn" @click="confirmLogout">Confirm Logout</button>
               <button class="logout-cancel-btn" @click="cancelLogout">Cancel</button>
             </div>
           </div>
         </div>
       </div>
      
      <!-- 侧边栏可选：如需带图标的AI菜单项可在此添加 -->
      <router-view />
    </div>
  </div>
</template>
<style>
body {
  font-family: Arial, sans-serif;
  background-color: #f5f5f5;
  margin:0
}
#app {
  min-height: 100vh;
}
/* 全局禁用交互状态：用于搜索进行时屏蔽顶部与其它点击，并显示禁止符号光标 */
.disable-interactions::after {
  content: '';
  position: fixed;
  inset: 0;
  z-index: 99999;
  cursor: not-allowed;
  background: rgba(0,0,0,0); /* 透明遮罩，仅用于拦截事件与显示光标 */
}
.disable-interactions .search-main-content,
.disable-interactions .main-nav,
.disable-interactions .sidebar-wrapper {
  filter: grayscale(0.1) opacity(0.95);
}
.layout-container {
  display: flex;
  min-height: 100vh;
}
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.main-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  padding: 16px 24px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.nav-btn-group {
  display: flex;
  gap: 16px;
}

/* 品牌横幅样式 */
.brand-banner {
  display: flex;
  align-items: center;
  gap: 16px;
  cursor: pointer;
  transition: transform 0.2s;
  padding: 8px;
  border-radius: 8px;
}

.brand-banner:hover {
  transform: scale(1.02);
  background: rgba(32, 81, 32, 0.05);
}

.brand-logo-img {
  height: 40px;
  width: 40px;
  min-width: 40px;
  border-radius: 6px;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

/* 使用本地 /nisit.png 作为徽标背景，保持为正方形 */
.brand-logo-nisit {
  background-image: url('/nisit.png');
  background-size: contain;
  background-position: center;
  background-repeat: no-repeat;
  background-color: #fff;
}

.brand-text {
  color: #5d4e37;
  font-size: 18px;
  font-weight: bold;
  letter-spacing: 0.5px;
}
.user-info {
  display: flex;
  align-items: center;
  gap: 12px;
  background: rgba(32,81,32,0.08);
  border-radius: 8px;
  padding: 8px 16px;
  transition: background 0.2s;
  cursor: pointer;
}
.user-info:hover {
  background: rgba(32,81,32,0.15);
}
.user-name {
  color: #205120;
  font-size: 16px;
  font-weight: 500;
  padding: 0 8px;
  border-radius: 4px;
  transition: background 0.2s;
}
.user-name:hover {
  background: #e6f2e6;
}
.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  object-fit: cover;
  border: 2px solid #205120;
}
.user-name {
  color: #205120;
  font-size: 16px;
  font-weight: 500;
}

/* 新增页面容器样式 */
.page-container {
  padding: 40px;
  background: #f7f7f7;
  min-height: 100vh;
}

.page-header {
  background: #fff;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  margin-bottom: 24px;
}

.page-header h1 {
  color: #205120;
  font-size: 28px;
  font-weight: bold;
  margin: 0 0 8px 0;
}

.page-header p {
  color: #666;
  font-size: 16px;
  margin: 0;
}

.page-content {
  background: #fff;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  text-align: center;
}

.page-content p {
  color: #666;
  font-size: 18px;
  margin: 0;
}
.logout-btn {
  background: #d9534f;
  color: #fff;
  border: none;
  border-radius: 6px;
  padding: 8px 18px;
  cursor: pointer;
  font-weight: bold;
  font-size: 15px;
  transition: background 0.2s;
  margin-left: 24px;
}
.logout-btn:hover {
  background: #c9302c;
}
/* 新增：右侧整体容器 */
.nav-right {
  display: flex;
  align-items: center;
  gap: 24px;
}

.login-btn {
  width: 100%;
  background: linear-gradient(90deg, #236a3a 0%, #3bb54a 100%);
  color: #fff;
  font-size: 22px;
  font-weight: bold;
  border: none;
  border-radius: 16px;
  padding: 18px 0;
  margin-top: 24px;
  margin-bottom: 18px;
  letter-spacing: 2px;
  box-shadow: 0 2px 8px #0001;
  cursor: pointer;
  transition: background 0.2s;
}
.login-btn:hover {
  background: linear-gradient(90deg, #1e5631 0%, #2ecc71 100%);
}

.login-input {
  width: 100%;
  padding: 14px 18px;
  border: 2px solid #236a3a;
  border-radius: 12px;
  font-size: 18px;
  margin-bottom: 18px;
  background: #eaf4ff;
  color: #222;
  outline: none;
  transition: border 0.2s;
}
.login-input:focus {
  border-color: #3bb54a;
}

.login-card {
  width: 420px;
  margin: 60px auto;
  background: #fff;
  border-radius: 32px;
  box-shadow: 0 8px 32px #0002;
  padding: 48px 36px 36px 36px;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.login-title {
  font-size: 2.4rem;
  font-weight: bold;
  color: #1e5631;
  margin-bottom: 32px;
  letter-spacing: 2px;
}

/* 登出确认弹窗样式 */
.logout-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
  animation: fadeIn 0.3s ease-out;
}

.logout-modal {
  background: white;
  border-radius: 16px;
  padding: 32px;
  text-align: center;
  max-width: 400px;
  width: 90%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: slideIn 0.4s ease-out;
}

.logout-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.logout-icon {
  font-size: 48px;
  margin-bottom: 8px;
  animation: bounce 0.6s ease-in-out;
}

.logout-title {
  color: #d9534f;
  font-size: 24px;
  font-weight: bold;
  margin: 0;
  line-height: 1.3;
}

.logout-message {
  color: #666;
  font-size: 16px;
  margin: 0;
  line-height: 1.5;
}

.logout-buttons {
  display: flex;
  gap: 12px;
  margin-top: 8px;
}

.logout-confirm-btn {
  background: #d9534f;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px 24px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(217, 83, 79, 0.3);
}

.logout-confirm-btn:hover {
  background: #c9302c;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(217, 83, 79, 0.4);
}

.logout-cancel-btn {
  background: #6c757d;
  color: white;
  border: none;
  border-radius: 8px;
  padding: 12px 24px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(108, 117, 125, 0.3);
}

.logout-cancel-btn:hover {
  background: #5a6268;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(108, 117, 125, 0.4);
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideIn {
  from { 
    opacity: 0;
    transform: translateY(-30px) scale(0.95);
  }
  to { 
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% {
    transform: translateY(0);
  }
  40% {
    transform: translateY(-8px);
  }
  60% {
    transform: translateY(-4px);
  }
}
</style>

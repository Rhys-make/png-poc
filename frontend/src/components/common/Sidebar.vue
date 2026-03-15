<template>
    <div class="sidebar">
      <nav class="sidebar-nav">
        <div class="nav-item" :class="{active: activeMenu==='dashboard'}" @click="goToAddData">
          <img class="nav-icon-img" src="https://img.icons8.com/color/48/000000/combo-chart--v1.png" />
          <span>NEW STANDARDS</span>
        </div>
        <div class="nav-item" :class="{active: activeMenu==='content'}" @click="$emit('change-view', 'content')">
          <img class="nav-icon-img" src="https://img.icons8.com/color/48/000000/folder-invoices--v1.png" />
          <span>Standards<br/>Development</span>
        </div>
        <div class="nav-item" :class="{active: activeMenu==='training'}" @click="$emit('change-view', 'training')">
          <img class="nav-icon-img" src="https://img.icons8.com/color/48/000000/graduation-cap--v1.png" />
          <span>Training Management</span>
        </div>
        <div class="nav-item" :class="{active: activeMenu==='certificates'}" @click="$emit('change-view', 'certificates')">
          <img class="nav-icon-img" src="https://img.icons8.com/color/48/000000/contract--v1.png" />
          <span>Certificates</span>
        </div>
        <div v-if="isAdmin()" class="nav-item" :class="{active: activeMenu==='manager'}" @click="goToManager">
          <img class="nav-icon-img" src="https://img.icons8.com/color/48/000000/maintenance--v1.png" />
          <span>Account Management</span>
        </div>
        <div class="nav-item" @click="goToSearch">
          <img class="nav-icon-img" src="https://img.icons8.com/color/48/000000/robot-2--v1.png" />
          <span>AI-Powered<br/>Compliance<br/>Intelligence</span>
        </div>
      </nav>
    </div>
  </template>
  
  <script setup>
import { useRouter } from 'vue-router'
import { isAdmin } from '../../stores/user.js'
import { ref } from 'vue'

const router = useRouter()

// 定义 activeMenu 属性
const activeMenu = ref('')

function goToAddData() {
  router.push('/add-data')
}
function goToSearch() {
  router.push('/search')
}
function goToManager() {
  router.push('/manager')
}
</script>
  
  <style scoped>
  /* 复制你最新的侧边栏样式 */
  .sidebar {
    width: 270px;
    background: #232323;
    color: #fff;
    display: flex;
    flex-direction: column;
    flex-shrink: 0;
    min-height: 100vh;
  }
  .sidebar-header {
    padding: 24px 24px 12px 24px;
    border-bottom: 1px solid #444;
  }
  .logo {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;
  }
  .logo-icon {
    width: 40px;
    height: 40px;
    background: #1bbf4c;
    border-radius: 50%;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 18px;
    font-weight: bold;
    color: #fff;
  }
  .logo-text {
    font-size: 22px;
    font-weight: bold;
    color: #fff;
  }
  .platform-name {
    font-size: 15px;
    color: #bdbdbd;
  }
  .sidebar-nav {
    padding: 32px 0 0 0;
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 6px;
  }
  .nav-item {
    display: flex;
    align-items: center;
    gap: 16px;
    padding: 12px 32px;
    cursor: pointer;
    border-radius: 8px;
    font-size: 17px;
    font-weight: 500;
    color: #fff;
    transition: background 0.2s, color 0.2s;
  }
  .nav-item.active {
    background: #444;
    color: #ffe082;
    box-shadow: 2px 0 0 0 #1bbf4c inset;
  }
  .nav-icon-img {
    width: 28px;
    height: 28px;
    object-fit: contain;
  }
  </style>
<template>
  <div class="manager-container">
    <div class="manager-header">
      <h1>Account Management</h1>
      <p>Administrator panel for managing user accounts</p>
    </div>
    
    <div class="manager-content">
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-icon">👥</div>
          <div class="stat-info">
            <div class="stat-number">{{ totalUsers }}</div>
            <div class="stat-label">Total Users</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">📊</div>
          <div class="stat-info">
            <div class="stat-number">{{ totalDocuments }}</div>
            <div class="stat-label">Total Documents</div>
          </div>
        </div>
      </div>

              <div class="management-section">
          <div class="section-header">
            <h2>User Management</h2>
            <div class="header-actions">
              <div class="search-container">
                <input 
                  v-model="searchKeyword" 
                  @input="onSearch"
                  type="text" 
                  placeholder="Search users by username..." 
                  class="search-input"
                />
                <button class="search-btn" @click="onSearch">🔍</button>
              </div>
              <button class="add-user-btn" @click="showAddUserModal = true">
                <span>+</span> Add User
              </button>
            </div>
          </div>
        
        <div class="user-table">
          <div class="table-header">
            <div class="header-cell">Username</div>
            <div class="header-cell">Role</div>
            <div class="header-cell">Password</div>
            <div class="header-cell">Actions</div>
          </div>
          
          <div class="table-body">
            <div v-for="user in users" :key="user.id" class="table-row">
              <div class="table-cell username-cell">
                <div class="user-avatar-small">👤</div>
                <span>{{ user.username }}</span>
              </div>
              <div class="table-cell">
                <span class="role-badge" :class="user.role || 'user'">{{ user.role || 'user' }}</span>
              </div>
              <div class="table-cell password-cell">
                <span class="password-mask">{{ user.password || '••••••••' }}</span>
              </div>
              <div class="table-cell actions-cell">
                <button class="action-btn edit-btn" @click="startEditUser(user)">
                  <span class="btn-icon">✏️</span>
                  Edit
                </button>
                <button class="action-btn delete-btn" @click="deleteUser(user.id)">
                  <span class="btn-icon">🗑️</span>
                  Delete
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Add User Modal -->
    <div v-if="showAddUserModal" class="modal-overlay" @click="showAddUserModal = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Add New User</h3>
          <button class="close-btn" @click="showAddUserModal = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>Username</label>
            <input v-model="newUser.username" type="text" placeholder="Enter username" />
          </div>
          <div class="form-group">
            <label>Password</label>
            <input v-model="newUser.password" type="password" placeholder="Enter password" />
          </div>
                     <div class="form-group">
             <label>Role</label>
             <select v-model="newUser.role" class="role-select">
               <option value="user">User</option>
               <option value="admin">Admin</option>
             </select>
           </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showAddUserModal = false">Cancel</button>
          <button class="save-btn" @click="addUser">Add User</button>
        </div>
      </div>
    </div>

    <!-- Edit User Modal -->
    <div v-if="showEditUserModal" class="modal-overlay" @click="showEditUserModal = false">
      <div class="modal-content" @click.stop>
        <div class="modal-header">
          <h3>Edit User</h3>
          <button class="close-btn" @click="showEditUserModal = false">×</button>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>Username</label>
            <input v-model="editUser.username" type="text" placeholder="Enter username" />
          </div>
          <div class="form-group">
            <label>Password</label>
            <input v-model="editUser.password" type="password" placeholder="Enter password" />
          </div>
                     <div class="form-group">
             <label>Role</label>
             <select v-model="editUser.role" class="role-select">
               <option value="user">User</option>
               <option value="admin">Admin</option>
             </select>
           </div>
        </div>
        <div class="modal-footer">
          <button class="cancel-btn" @click="showEditUserModal = false" :disabled="isUpdating">Cancel</button>
          <button class="save-btn" @click="updateUser" :disabled="isUpdating">
            <span v-if="isUpdating">Updating...</span>
            <span v-else>Update User</span>
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { API_BASE_URL, API_ENDPOINTS, authenticatedFetch } from '../../config/api.js'

// Token过期处理函数
const handleTokenExpired = () => {
  console.error('Token expired or invalid')
  localStorage.removeItem('authToken')
  localStorage.removeItem('authTokenSaveTime')
  window.location.href = '/login'
}

// Reactive data
const totalUsers = ref(0)
const totalDocuments = ref(0)
const users = ref([])
const showAddUserModal = ref(false)
const showEditUserModal = ref(false)
const newUser = ref({
  username: '',
  password: '',
  role: 'user'
})
const editUser = ref({
  id: null,
  username: '',
  password: '',
  role: 'user'
})
const searchKeyword = ref('')
const isUpdating = ref(false)

// Methods
const loadData = async (username = '') => {
  try {
    const token = localStorage.getItem('authToken')
    let url = `${API_BASE_URL}${API_ENDPOINTS.GET_USERS}`
    
    // 如果有搜索关键词，添加到URL参数中
    if (username && username.trim()) {
      url += `?username=${encodeURIComponent(username.trim())}`
    }
    
    const response = await authenticatedFetch(url, {
      method: 'GET'
    })
    
    const data = await response.json()
    if (data.code === 200) {
      users.value = data.data
      // 更新总用户数
      totalUsers.value = data.data.length
    } else if (data.code === 401) {
      // Token过期或无效，跳转到登录页面
      handleTokenExpired()
      return
    } else {
      console.error('Failed to get the user list:', data.message)
      alert(data.message || 'Failed to obtain the user list')
    }
  } catch (error) {
    console.error('Network error:', error)
    alert('Network error, failed to get the user list')
  }
  
  // 从 localStorage 读取文档总数
  const storedTotal = localStorage.getItem('totalDocuments')
  totalDocuments.value = storedTotal ? parseInt(storedTotal) : 0
}

const onSearch = async () => {
  await loadData(searchKeyword.value)
}

const startEditUser = (user) => {
  editUser.value = {
    id: user.id,
    username: user.username,
    password: user.password,
    role: user.role || 'user'
  }
  showEditUserModal.value = true
}

const updateUser = async () => {
  if (!editUser.value.username.trim() || !editUser.value.password.trim()) {
    alert('Please fill in the username and password')
    return
  }
  
  isUpdating.value = true
  
  try {
    const formData = new FormData()
    formData.append('username', editUser.value.username.trim())
    formData.append('password', editUser.value.password.trim())
    formData.append('role', editUser.value.role)
    
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.UPDATE_USER}/${editUser.value.id}`, {
      method: 'PUT',
      body: formData
    })
    
    const data = await response.json()
    if (data.code === 200) {
      alert('User updated successfully')
      showEditUserModal.value = false
      editUser.value = { id: null, username: '', password: '', role: 'user' }
      // 重新加载用户列表
      await loadData('')
      // totalUsers 会在 loadData 中自动更新
    } else if (data.code === 401) {
      // Token过期或无效，跳转到登录页面
      handleTokenExpired()
      return
    } else {
      alert(data.message || 'Failed to update user')
    }
  } catch (error) {
    console.error('Network error:', error)
    alert('Network error, failed to update user')
  } finally {
    isUpdating.value = false
  }
}

const deleteUser = async (userId) => {
  if (!confirm('Are you sure you want to delete this user?')) {
    return
  }
  
  try {
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.DELETE_USER}/${userId}`, {
      method: 'DELETE'
    })
    
    const data = await response.json()
    if (data.code === 200) {
      alert('User deleted successfully')
      // 重新加载用户列表
      await loadData('')
      // totalUsers 会在 loadData 中自动更新
    } else if (data.code === 401) {
      // Token过期或无效，跳转到登录页面
      handleTokenExpired()
      return
    } else {
      alert(data.message || 'Failed to delete user')
    }
  } catch (error) {
    console.error('Network error:', error)
    alert('Network error, failed to delete user')
  }
}

const addUser = async () => {
  if (!newUser.value.username.trim() || !newUser.value.password.trim()) {
    alert('Please fill in the username and password')
    return
  }
  
  try {
    const formData = new FormData()
    formData.append('username', newUser.value.username.trim())
    formData.append('password', newUser.value.password.trim())
    formData.append('role', newUser.value.role)
    
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.CREATE_USER}`, {
      method: 'POST',
      body: formData
    })
    
    const data = await response.json()
    if (data.code === 200) {
      alert('User created successfully')
      showAddUserModal.value = false
      newUser.value = { username: '', password: '', role: 'user' }
      // 重新加载用户列表
      await loadData('')
      // totalUsers 会在 loadData 中自动更新
    } else if (data.code === 401) {
      // Token过期或无效，跳转到登录页面
      handleTokenExpired()
      return
    } else {
      alert(data.message || 'Failed to create user')
    }
  } catch (error) {
    console.error('Network error:', error)
    alert('Network error, failed to create user')
  }
}

onMounted(() => {
  // 检查token是否存在
  const token = localStorage.getItem('authToken')
  if (!token) {
    handleTokenExpired()
    return
  }
  
  loadData()
  
  // 定期更新文档数量（每30秒更新一次）
  setInterval(() => {
    const storedTotal = localStorage.getItem('totalDocuments')
    totalDocuments.value = storedTotal ? parseInt(storedTotal) : 0
  }, 30000)
})
</script>

<style scoped>
.manager-container {
  padding: 24px;
  background: #f5f5f5;
  min-height: 100vh;
}

.manager-header {
  margin-bottom: 32px;
}

.manager-header h1 {
  font-size: 28px;
  color: #333;
  margin-bottom: 8px;
}

.manager-header p {
  color: #666;
  font-size: 16px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
  gap: 24px;
  margin-bottom: 32px;
}

.stat-card {
  background: white;
  padding: 24px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  gap: 16px;
}

.stat-icon {
  font-size: 32px;
  width: 60px;
  height: 60px;
  background: #f0f8ff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.stat-number {
  font-size: 24px;
  font-weight: bold;
  color: #333;
  margin-bottom: 4px;
}

.stat-label {
  color: #666;
  font-size: 14px;
}

.management-section {
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  overflow: hidden;
}

.section-header {
  padding: 24px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.search-container {
  display: flex;
  align-items: center;
  background: white;
  border: 2px solid #e9ecef;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  transition: all 0.2s ease;
}

.search-container:focus-within {
  border-color: #205120;
  box-shadow: 0 4px 12px rgba(32, 81, 32, 0.15);
}

.search-input {
  padding: 12px 16px;
  border: none;
  outline: none;
  background: transparent;
  font-size: 14px;
  min-width: 250px;
  color: #333;
}

.search-input::placeholder {
  color: #999;
  font-style: italic;
}

.search-btn {
  background: linear-gradient(135deg, #205120 0%, #388e3c 100%);
  color: white;
  border: none;
  padding: 12px 16px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 600;
  transition: all 0.2s ease;
}

.search-btn:hover {
  background: linear-gradient(135deg, #388e3c 0%, #205120 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(32, 81, 32, 0.3);
}

.section-header h2 {
  font-size: 20px;
  color: #333;
  margin: 0;
}

.add-user-btn {
  background: linear-gradient(135deg, #1bbf4c 0%, #16a042 100%);
  color: white;
  border: none;
  padding: 12px 24px;
  border-radius: 12px;
  cursor: pointer;
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: all 0.2s ease;
  box-shadow: 0 4px 12px rgba(27, 191, 76, 0.2);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.add-user-btn:hover {
  background: linear-gradient(135deg, #16a042 0%, #1bbf4c 100%);
  transform: translateY(-2px);
  box-shadow: 0 6px 16px rgba(27, 191, 76, 0.3);
}

.user-table {
  width: 100%;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.table-header {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1.5fr;
  padding: 20px 24px;
  background: linear-gradient(135deg, #205120 0%, #388e3c 100%);
  font-weight: 600;
  color: white;
  font-size: 14px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.header-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.table-body {
  max-height: 500px;
  overflow-y: auto;
}

.table-row {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr 1.5fr;
  padding: 18px 24px;
  border-bottom: 1px solid #f0f0f0;
  align-items: center;
  transition: all 0.2s ease;
}

.table-row:hover {
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.table-cell {
  color: #333;
  font-size: 14px;
}

.username-cell {
  display: flex;
  align-items: center;
  gap: 12px;
  font-weight: 500;
}

.user-avatar-small {
  width: 32px;
  height: 32px;
  background: linear-gradient(135deg, #205120 0%, #388e3c 100%);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  color: white;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.password-cell {
  font-family: 'Courier New', monospace;
  color: #666;
}

.password-mask {
  background: #f8f9fa;
  padding: 4px 8px;
  border-radius: 4px;
  border: 1px solid #e9ecef;
}

.actions-cell {
  display: flex;
  gap: 8px;
}

.role-badge {
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  transition: all 0.2s ease;
}

.role-badge.admin {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%);
  color: white;
}

.role-badge.user {
  background: linear-gradient(135deg, #4ecdc4 0%, #44a08d 100%);
  color: white;
}

.role-badge:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
}

.status-badge {
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.status-badge.active {
  background: #51cf66;
  color: white;
}

.status-badge.inactive {
  background: #868e96;
  color: white;
}

.action-btn {
  padding: 8px 16px;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 12px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: all 0.2s ease;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.btn-icon {
  font-size: 14px;
}

.edit-btn {
  background: linear-gradient(135deg, #339af0 0%, #228be6 100%);
  color: white;
}

.edit-btn:hover {
  background: linear-gradient(135deg, #228be6 0%, #1c7ed6 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(51, 154, 240, 0.3);
}

.delete-btn {
  background: linear-gradient(135deg, #ff6b6b 0%, #fa5252 100%);
  color: white;
}

.delete-btn:hover {
  background: linear-gradient(135deg, #fa5252 0%, #e03131 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(255, 107, 107, 0.3);
}

/* Modal Styles */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: white;
  border-radius: 12px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-header {
  padding: 24px;
  border-bottom: 1px solid #eee;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.modal-header h3 {
  margin: 0;
  color: #333;
}

.close-btn {
  background: none;
  border: none;
  font-size: 24px;
  cursor: pointer;
  color: #666;
}

.close-btn:hover {
  color: #333;
}

.modal-body {
  padding: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  color: #333;
  font-weight: 500;
}

.form-group input,
.form-group select {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
}

.form-group input:focus,
.form-group select:focus {
  outline: none;
  border-color: #1bbf4c;
}

.modal-footer {
  padding: 24px;
  border-top: 1px solid #eee;
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}

.cancel-btn {
  padding: 10px 20px;
  border: 1px solid #ddd;
  background: white;
  color: #333;
  border-radius: 6px;
  cursor: pointer;
}

.cancel-btn:hover {
  background: #f8f9fa;
}

.save-btn {
  padding: 10px 20px;
  background: #1bbf4c;
  color: white;
  border: none;
  border-radius: 6px;
  cursor: pointer;
}

.save-btn:hover:not(:disabled) {
  background: #16a042;
}

.save-btn:disabled {
  background: #ccc;
  color: #666;
  cursor: not-allowed;
}

.cancel-btn:disabled {
  background: #f5f5f5;
  color: #ccc;
  cursor: not-allowed;
}
</style> 
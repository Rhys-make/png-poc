<template>
  <div class="layout-container">
    <Sidebar @change-view="handleSidebarChange" />
    <!-- 主内容区域 -->
    <div class="main-content">
      <!-- 欢迎弹窗 -->
      <div v-if="showWelcomeModal" class="welcome-modal-overlay" @click="closeWelcomeModal">
        <div class="welcome-modal" @click.stop>
          <div class="welcome-content">
            <div class="welcome-icon">🎉</div>
            <h2 class="welcome-title">{{ welcomeMessage }}</h2>
            <p class="welcome-subtitle">We're glad to see you!</p>
            <button class="welcome-btn" @click="closeWelcomeModal">Get Started</button>
          </div>
        </div>
      </div>
      <div class="dashboard-bg">
        <div class="filter-bar">
          <input class="filter-input" placeholder="Name" v-model="filter.name" />
          <input class="filter-input" placeholder="Category" v-model="filter.category" />
          <select class="filter-select" v-model="filter.status">
            <option value="">Status</option>
            <option value="draft_proposal">Draft Proposal</option>
            <option value="review">Review</option>
            <option value="public_comment">Public Comment</option>
            <option value="ballot_approval">Ballot & Approval</option>
            <option value="final_publication">Final Publication</option>
          </select>
          <input class="filter-input" placeholder="User Name" v-model="filter.username" />
          <div class="date-picker-container">
            <input 
              class="filter-date" 
              type="date" 
              v-model="filter.upload_time"
              @change="onDateChange"
              :max="getCurrentDate()"
            />
            <div class="date-picker-icon">📅</div>
          </div>
          <select class="filter-select" v-model="filter.access">
            <option value="">Access</option>
            <option value="Free">Free</option>
            <option value="Paid">Paid</option>
          </select>
          <button class="filter-btn" @click="onFilter">Filter</button>
          <button class="reset-btn" @click="onReset">Reset</button>
          <router-link class="new-btn" to="/add-data">New Standards</router-link>
        </div>
        <div class="table-wrap">
          <table class="content-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Category</th>
                <th style="min-width: 160px;">Status</th>
                <th>User Name</th>
                <th>Upload Time</th>
                <th>Access</th>
                                 <th class="actions-header">Actions</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="item in pagedData" :key="item.id">
                <td>{{ item.title }}</td>
                <td><span class="industry-label">{{ item.industry }}</span></td>
                <td style="min-width: 160px;">
                  <span class="chip" :class="getChipClass(item.stagename, item.status)">
                    <i class="chip__dot"></i>
                    <span class="chip__text">{{ item.stagename }}</span>
                  </span>
                </td>
                <td>{{ item.source }}</td>
                <td>{{ item.upload_time }}</td>
                <td>
                  <span v-if="item.access === 'Free'" class="access-label access-free">🟢 Free</span>
                  <span v-else class="access-label access-paid">🔒 Paid</span>
                </td>
                                 <td class="actions-cell">
                   <div class="actions-container">
                     <button class="action-link view-link" @click="handleView(item)" title="View document details">
                       View
                     </button>
                      <button class="action-link edit-link" @click="handleEdit(item)" title="Edit document information">
                       Edit
                     </button>
                      <button class="action-link download-link" @click="handleDownload(item)" :class="{ 'downloading': downloadingFiles.has(item.id) }" :disabled="downloadingFiles.has(item.id)" title="Download document file">
                       <span v-if="downloadingFiles.has(item.id)" class="loading-spinner-small"></span>
                       <span v-else>{{ downloadingFiles.has(item.id) ? 'Downloading...' : 'Download' }}</span>
                     </button>
                      <button class="action-link delete-link" @click="handleDelete(item)" :class="{ 'deleting': deletingFiles.has(item.id) }" :disabled="deletingFiles.has(item.id)" title="Delete document">
                       <span v-if="deletingFiles.has(item.id)" class="loading-spinner-small"></span>
                       <span v-else>Delete</span>
                     </button>
                   </div>
                 </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="pagination-bar">
          <button class="page-btn" @click="goToPage(currentPage-1)">&lt;</button>
          <button v-for="page in totalPages" :key="page" class="page-btn" :class="{active: page===currentPage}" @click="goToPage(page)">{{ page }}</button>
          <button class="page-btn" @click="goToPage(currentPage+1)">&gt;</button>
        </div>
      </div>
    </div>
    <!-- 访问密钥弹窗 -->
    <div v-if="showAccessKeyModal" class="modal-overlay">
      <div class="modal-dialog access-modal">
        <div class="modal-header">
          <span class="modal-title"><span class="title-icon">🔐</span> Enter Access Key</span>
          <span class="modal-close" @click="closeAccessKeyModal">×</span>
        </div>
        <div class="modal-body">
          <div class="access-subtitle">This document is protected. Please enter the secret key to continue.</div>
          <div class="form-group">
            <label>Secret Key</label>
            <div class="input-with-icon">
              <span class="left-icon">🔒</span>
              <input
                class="modal-input"
                :type="showAccessKey ? 'text' : 'password'"
                v-model="accessKeyInput"
                placeholder="Please enter the secret key"
                @keyup.enter="submitAccessKey"
                :disabled="accessVerifying"
              />
              <button class="toggle-visibility" type="button" @click="showAccessKey = !showAccessKey" :disabled="accessVerifying">
                {{ showAccessKey ? 'Hide' : 'Show' }}
              </button>
            </div>
            <div v-if="accessErrorMsg" class="error-text">{{ accessErrorMsg }}</div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="save-btn" @click="submitAccessKey" :disabled="accessVerifying">
            <span v-if="accessVerifying" class="loading-spinner-small" style="margin-right:6px;"></span>
            {{ accessVerifying ? 'Verifying...' : 'Confirm' }}
          </button>
          <button class="cancel-btn" @click="closeAccessKeyModal" :disabled="accessVerifying">Cancel</button>
        </div>
      </div>
    </div>
    <!-- 编辑弹窗 -->
    <div v-if="showEditDialog" class="modal-overlay">
      <div class="modal-dialog">
        <div class="modal-header">
          <span class="modal-title">Edit Document</span>
          <span class="modal-close" @click="closeEditDialog">×</span>
        </div>
        <div class="modal-body">
          <div class="form-group">
            <label>Access:</label>
            <select v-model="editForm.access">
              <option value="Free">Free</option>
              <option value="Paid">Paid</option>
            </select>
          </div>
          <div class="form-group">
            <label>File Name:</label>
            <input 
              type="text" 
              v-model="editForm.filename" 
              placeholder="Please enter the file name."
              class="modal-input"
            />
          </div>
          <div class="form-group">
            <label>File upload:</label>
            <div class="file-upload-area" @drop="handleEditFileDrop" @dragover.prevent @dragenter.prevent>
              <input type="file" style="display:none" ref="editFileInput" @change="handleEditFileChange" />
              <div v-if="!editForm.file" class="upload-placeholder" @click="$refs.editFileInput.click()">
                <div class="upload-icon">📁</div>
                <div class="upload-text">Click to select a file or drag a file here</div>
                <div class="upload-hint">Supports PDF, DOCX, TXT formats</div>
              </div>
              <div v-else class="file-info">
                <div class="file-icon">📄</div>
                <div class="file-details">
                  <div class="file-name">{{ editFileName }}</div>
                  <div class="file-size">{{ editForm.file.size ? (editForm.file.size/1024).toFixed(2) + ' KB' : '' }}</div>
                </div>
                <button type="button" class="remove-file-btn" @click.stop="removeEditFile">×</button>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button class="save-btn" @click="saveEdit" :disabled="!editForm.file || !editForm.filename.trim() || editLoading"
            :style="editLoading ? 'background:#bdbdbd; color:#fff; cursor:not-allowed; opacity:0.7;' : ''"
          >
            Save
          </button>
                  <span v-if="editLoading" class="loading-container-inline">
          <span class="loading-spinner-small"></span>
          <span class="loading-text-small">Uploading, please wait...</span>
        </span>
          <button class="cancel-btn" @click="closeEditDialog">Cancel</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import Sidebar from '../../components/common/Sidebar.vue'
import { API_BASE_URL, API_ENDPOINTS, authenticatedFetch } from '../../config/api.js'

export default {
  name: 'ContentList',
  components: {
    Sidebar
  },
  emits: ['change-view'],
  data() {
    return {
      tableData: [],
      currentPage: 1,
      pageSize: 10,
      loading: false,
      filter: {
        name: '',
        category: '',
        status: '',
        username: '',
        upload_time: '',
        access: ''
      },
      showEditDialog: false,
      editForm: {
        id: null,
        access: 'Free',
        filename: '',
        file: null
      },
      editFileName: '',
      editLoading: false,
      // 访问密钥弹窗状态
      showAccessKeyModal: false,
      accessKeyInput: '',
      accessErrorMsg: '',
      accessVerifying: false,
      showAccessKey: false,
      // 待执行的受限操作
      pendingAction: null,
      pendingItem: null,
      // 欢迎弹窗相关
      showWelcomeModal: false,
      welcomeMessage: '',
             // 下载状态
       downloadingFiles: new Set(),
       // 删除状态
       deletingFiles: new Set()
    }
  },
  async mounted() {
    await this.loadData();
    this.showWelcomeMessage();
  },
  watch: {
    // 当组件显示时刷新数据
    $route: {
      handler() {
        this.loadData();
      },
      immediate: true
    }
  },
  computed: {
    pagedData() {
      const start = (this.currentPage - 1) * this.pageSize;
      return this.tableData.slice(start, start + this.pageSize);
    },
    totalPages() {
      return Math.ceil(this.tableData.length / this.pageSize);
    }
  },
  methods: {
    // Paid 文档访问校验：通过弹窗输入密钥
    async ensureAccess(item, actionName) {
      if ((item.access || 'Free') !== 'Paid') {
        return true;
      }
      this.pendingAction = actionName;
      this.pendingItem = item;
      this.accessKeyInput = '';
      this.accessErrorMsg = '';
      this.showAccessKeyModal = true;
      return false;
    },
    closeAccessKeyModal() {
      this.showAccessKeyModal = false;
      this.accessKeyInput = '';
      this.accessErrorMsg = '';
      this.accessVerifying = false;
      this.pendingAction = null;
      this.pendingItem = null;
    },
    async submitAccessKey() {
      if (!this.accessKeyInput.trim()) {
        this.accessErrorMsg = 'Secret key is required';
        return;
      }
      this.accessVerifying = true;
      try {
        const formData = new FormData();
        formData.append('access', 'paid');
        formData.append('secret_key', this.accessKeyInput.trim());
        const resp = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.VERIFY_ACCESS}`, {
          method: 'POST',
          body: formData
        });
        const data = await resp.json();
        if (data.code === 10000 && data.data && data.data.verified) {
          const item = this.pendingItem;
          const action = this.pendingAction;
          this.closeAccessKeyModal();
          if (action === 'view') this.onView(item);
          else if (action === 'edit') this.onEdit(item);
          else if (action === 'download') this.onDownload(item);
          else if (action === 'delete') this.onDelete(item);
        } else {
          this.accessErrorMsg = data.message || 'Verification failed';
        }
      } catch (e) {
        this.accessErrorMsg = 'Network error';
      } finally {
        this.accessVerifying = false;
      }
    },
    async handleView(item) {
      const ok = await this.ensureAccess(item, 'view');
      if (!ok) return;
      this.onView(item);
    },
    async handleEdit(item) {
      const ok = await this.ensureAccess(item, 'edit');
      if (!ok) return;
      this.onEdit(item);
    },
    async handleDownload(item) {
      const ok = await this.ensureAccess(item, 'download');
      if (!ok) return;
      await this.onDownload(item);
    },
    async handleDelete(item) {
      const ok = await this.ensureAccess(item, 'delete');
      if (!ok) return;
      await this.onDelete(item);
    },
    getChipClass(stagename, status) {
      // 根据阶段名优先映射颜色；若无法识别，回落到 status 数值
      const name = (stagename || '').toString().toLowerCase();
      if (name.includes('draft')) return 'chip--draft';
      if (name.includes('review')) return 'chip--review';
      if (name.includes('comment')) return 'chip--comment';
      if (name.includes('ballot') || name.includes('approval')) return 'chip--ballot';
      if (name.includes('final') || name.includes('publication')) return 'chip--final';
      // 回落：根据状态码
      if (status === 2) return 'chip--success';
      if (status === 1) return 'chip--warning';
      return 'chip--neutral';
    },
    async loadData() {
      this.loading = true;
      try {
        // 拼接查询参数
        const params = new URLSearchParams();
        if (this.filter.name) params.append('filename', this.filter.name);
        if (this.filter.category) params.append('classification', this.filter.category); // 修改：category -> classification
        if (this.filter.status) params.append('status', this.filter.status);
        if (this.filter.username) params.append('username', this.filter.username);
        if (this.filter.upload_time) params.append('upload_time', this.filter.upload_time);
        if (this.filter.access) params.append('access', this.filter.access);
        
        console.log('=== 调试信息 ===');
        console.log('filter对象:', this.filter);
        console.log('upload_time值:', this.filter.upload_time);
        console.log('upload_time类型:', typeof this.filter.upload_time);
        console.log('发送的过滤参数:', {
          name: this.filter.name,
          category: this.filter.category,
          status: this.filter.status,
          username: this.filter.username,
          upload_time: this.filter.upload_time,
          access: this.filter.access
        });
        
        const url = params.toString()
                  ? `${API_BASE_URL}${API_ENDPOINTS.SELECT_DOCUMENTS}?${params.toString()}`
        : `${API_BASE_URL}${API_ENDPOINTS.SELECT_DOCUMENTS}`;
        
        console.log('请求URL:', url);
        console.log('参数字符串:', params.toString());
        
        const response = await authenticatedFetch(url, {
          method: 'GET'
        });
        const data = await response.json();
        console.log('后端返回数据:', data);
        
        if (data.code === 200) {
          console.log('后端返回的原始数据数量:', data.data.length);
          console.log('用户选择的日期:', this.filter.upload_time);
          
          // 如果用户选择了日期，直接显示后端的过滤结果
          if (this.filter.upload_time) {
            console.log('应用日期过滤，显示指定日期的所有文件');
            console.log('日期过滤条件:', this.filter.upload_time);
            
            // 验证后端返回的数据是否都符合日期条件
            const filteredData = data.data.filter(item => {
              const itemDate = new Date(item.upload_time);
              const filterDate = new Date(this.filter.upload_time);
              const itemDateStr = itemDate.toISOString().split('T')[0];
              const filterDateStr = filterDate.toISOString().split('T')[0];
              console.log(`文件 ${item.filename}: 上传时间=${item.upload_time}, 日期=${itemDateStr}, 过滤日期=${filterDateStr}, 匹配=${itemDateStr === filterDateStr}`);
              return itemDateStr === filterDateStr;
            });
            
            console.log('前端验证后的数据数量:', filteredData.length);
            
            this.tableData = filteredData.map(item => {
              console.log('每条数据的stagenames:', item.stagenames);
              return {
                id: item.id,
                number: item.filename,
                title: item.filename,
                industry: item.classification,
                status: item.status,         // 用后端返回的status (0,1,2)
                stagename: item.stagenames,  // 用后端返回的stagenames（复数）
                source: item.username,
                upload_time: item.upload_time,
                access: item.access || 'Free'
              };
            });
          } else {
            console.log('未选择日期，按文件名分组显示最新版本');
            // 如果没有选择日期，则按原来的逻辑处理（按filename分组，保留upload_time最大的那条）
            const latestMap = {};
            data.data.forEach(item => {
              const key = item.filename;
              if (!latestMap[key] || new Date(item.upload_time) > new Date(latestMap[key].upload_time)) {
                latestMap[key] = item;
              }
            });
            const latestList = Object.values(latestMap);
            this.tableData = latestList.map(item => {
              console.log('每条数据的stagenames:', item.stagenames);
              return {
                id: item.id,
                number: item.filename,
                title: item.filename,
                industry: item.classification,
                status: item.status,         // 用后端返回的status (0,1,2)
                stagename: item.stagenames,  // 用后端返回的stagenames（复数）
                source: item.username,
                upload_time: item.upload_time,
                access: item.access || 'Free'
              };
            });
          }
          console.log('处理后的表格数据数量:', this.tableData.length);
          console.log('处理后的表格数据:', this.tableData);
          
          // 将文档总数存储到 localStorage
          localStorage.setItem('totalDocuments', this.tableData.length.toString());
        } else {
          console.error('获取数据失败:', data.message);
        }
      } catch (error) {
        console.error('网络错误:', error);
      } finally {
        this.loading = false;
      }
    },
    onFilter() {
      this.currentPage = 1;
      this.loadData();
    },
    onReset() {
      this.filter = {
        name: '',
        category: '',
        status: '',
        username: '',
        upload_time: '',
        access: ''
      };
      this.currentPage = 1;
      this.loadData();
    },
    goToPage(page) {
      if (page < 1 || page > this.totalPages) return;
      this.currentPage = page;
    },
         async onDelete(item) {
       if (!confirm('Are you sure you want to delete this document?')) return;
       
       // 防止重复删除
       if (this.deletingFiles.has(item.id)) {
         return;
       }
       
       // 添加删除状态
       this.deletingFiles.add(item.id);
       
       try {
         const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.DELETE_DOCUMENT}/${item.id}`, {
           method: 'DELETE'
         });
         const data = await response.json();
         if (data.code === 200) {
           alert('Deletion successful.');
           this.loadData();
         } else {
           alert(data.message || '删除失败');
         }
       } catch (e) {
         alert('网络错误，删除失败');
       } finally {
         // 移除删除状态
         this.deletingFiles.delete(item.id);
       }
     },
    async onDownload(item) {
      // 防止重复下载
      if (this.downloadingFiles.has(item.id)) {
        return;
      }
      
      // 添加下载状态
      this.downloadingFiles.add(item.id);
      
      try {
        const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.DOWNLOAD}?filename=${encodeURIComponent(item.title)}`, {
          method: 'GET',
          skipJsonParse: true // 跳过JSON解析，直接返回response
        });
        
        if (response.ok) {
          // 创建下载链接
          const blob = await response.blob();
          const url = window.URL.createObjectURL(blob);
          const a = document.createElement('a');
          a.href = url;
          a.download = item.title;
          document.body.appendChild(a);
          a.click();
          window.URL.revokeObjectURL(url);
          document.body.removeChild(a);
        } else {
          const errorData = await response.json();
          alert(errorData.message || 'Download failed');
        }
      } catch (error) {
        console.error('Download error:', error);
        alert('Network error, download failed');
      } finally {
        // 移除下载状态
        this.downloadingFiles.delete(item.id);
      }
    },
    onView(item) {
      this.$router.push({ path: '/standard', query: { id: item.id } });
    },
    onEdit(item) {
      this.editForm.id = item.id;
      this.editForm.access = item.access || 'Free';
      this.editForm.file = null;
      this.editFileName = '';
      this.showEditDialog = true;
    },
    handleEditFileChange(e) {
      const file = e.target.files[0];
      if (file) {
        this.editForm.file = file;
        this.editFileName = file.name;
      }
    },
    handleEditFileDrop(e) {
      e.preventDefault();
      const file = e.dataTransfer.files[0];
      if (file) {
        this.editForm.file = file;
        this.editFileName = file.name;
      }
    },
    removeEditFile() {
      this.editForm.file = null;
      this.editFileName = '';
    },
    closeEditDialog() {
      this.showEditDialog = false;
    },
    async saveEdit() {
      if (!this.editForm.file) {
        alert('请选择一个文件进行更新。');
        return;
      }
      
      if (!this.editForm.filename.trim()) {
        alert('Please enter a file name');
        return;
      }
      
      this.editLoading = true;
      const formData = new FormData();
      formData.append('access', this.editForm.access);
      formData.append('file', this.editForm.file);
      formData.append('custom_filename', this.editForm.filename.trim());
      try {
        const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.UPDATE_DOCUMENT}/${this.editForm.id}`, {
          method: 'PUT',
          body: formData
        });
        const data = await response.json();
        if (data.code === 200) {
          alert('Modification successful!');
          this.showEditDialog = false;
          this.loadData();
        } else {
          alert(data.message || 'Modification failed. Please try again.');
        }
      } catch (error) {
        console.error('Network error:', error);
        alert('Network error, modification failed.');
      } finally {
        this.editLoading = false;
        console.error('网络错误:', error);
        alert('Network error. Modification failed.。');
      }
    },
    handleSidebarChange(view) {
      this.$emit('change-view', view)
    },
    showWelcomeMessage() {
      // 检查是否是从登录页面跳转过来的
      const showWelcome = localStorage.getItem('showWelcomeModal');
      if (showWelcome !== 'true') {
        return; // 如果不是登录后首次访问，不显示弹窗
      }
      
      // 从localStorage获取用户信息
      const userInfoStr = localStorage.getItem('userInfo');
      if (userInfoStr) {
        try {
          const userInfo = JSON.parse(userInfoStr);
          const userRole = userInfo.role || 'user';
          const username = userInfo.username || 'user';
          
          // 根据用户角色设置欢迎消息
          if (userRole === 'admin') {
            this.welcomeMessage = `Welcome admin ${username} to our Digital Platform.`;
          } else {
            this.welcomeMessage = `Welcome user ${username} to our Digital Platform.`;
          }
          
          // 显示欢迎弹窗
          this.showWelcomeModal = true;
          
          // 清除标记，确保下次不会再次显示
          localStorage.removeItem('showWelcomeModal');
        } catch (error) {
          console.error('解析用户信息失败:', error);
        }
      }
    },
    closeWelcomeModal() {
      this.showWelcomeModal = false;
    },
    onDateChange() {
      // 当日期选择器值改变时，触发loadData以应用新的过滤条件
      this.loadData();
    },
    getCurrentDate() {
      const today = new Date();
      const year = today.getFullYear();
      const month = String(today.getMonth() + 1).padStart(2, '0');
      const day = String(today.getDate()).padStart(2, '0');
      return `${year}-${month}-${day}`;
    }
  }
}
</script>

<style scoped>
.layout-container {
  display: flex;
  min-height: 100vh;
}

.main-content {
  flex: 1;
  background: #f7f7f7;
}

.dashboard-bg {
  min-height: 100vh;
  background: #f7f7f7;
  padding: 0 0 40px 0;
}
.filter-bar {
  display: flex;
  gap: 12px;
  align-items: center;
  background: #fff;
  padding: 18px 16px 10px 16px;
  border-radius: 8px;
  margin: 24px 12px 0 12px;
  box-shadow: 0 2px 8px 0 rgba(60, 60, 60, 0.04);
}
.filter-input, .filter-date {
  padding: 7px 12px;
  border: 1.2px solid #d0d0d0;
  border-radius: 5px;
  font-size: 15px;
  width: 160px;
  background: #fafbfc;
}

/* 日期选择器容器样式 */
.date-picker-container {
  position: relative;
  display: inline-block;
}

.date-picker-container .filter-date {
  padding-right: 35px; /* 为图标留出空间 */
  cursor: pointer;
}

.date-picker-container .filter-date:focus {
  border-color: #205120;
  box-shadow: 0 0 0 2px rgba(32, 81, 32, 0.1);
  outline: none;
}

.date-picker-icon {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  pointer-events: none;
  font-size: 16px;
  color: #666;
}

/* 自定义日期选择器样式 */
.date-picker-container input[type="date"]::-webkit-calendar-picker-indicator {
  background: transparent;
  bottom: 0;
  color: transparent;
  cursor: pointer;
  height: auto;
  left: 0;
  position: absolute;
  right: 0;
  top: 0;
  width: auto;
}

.date-picker-container input[type="date"]::-webkit-datetime-edit {
  color: #333;
}

.date-picker-container input[type="date"]::-webkit-datetime-edit-fields-wrapper {
  padding: 0;
}

.date-picker-container input[type="date"]::-webkit-datetime-edit-text {
  color: #999;
}

.date-picker-container input[type="date"]::-webkit-datetime-edit-month-field,
.date-picker-container input[type="date"]::-webkit-datetime-edit-day-field,
.date-picker-container input[type="date"]::-webkit-datetime-edit-year-field {
  color: #333;
}
.filter-select {
  padding: 7px 12px;
  border: 1.2px solid #d0d0d0;
  border-radius: 5px;
  font-size: 15px;
  background: #fafbfc;
}
.filter-btn {
  background: #205120;
  color: #fff;
  font-size: 15px;
  border: none;
  border-radius: 5px;
  padding: 7px 22px;
  cursor: pointer;
  font-weight: 600;
}
.reset-btn {
  background: #fff;
  color: #205120;
  border: 1.2px solid #205120;
  font-size: 15px;
  border-radius: 5px;
  padding: 7px 22px;
  cursor: pointer;
  font-weight: 600;
}
.new-btn {
  background: #f7b500;
  color: #222;
  font-size: 15px;
  border: none;
  border-radius: 5px;
  padding: 10px 28px;
  margin-left: auto;
  font-weight: 600;
  cursor: pointer;
  text-decoration: none;
}
.table-wrap {
  overflow-x: auto;
  margin: 18px 12px 0 12px;
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 8px 0 rgba(60, 60, 60, 0.04);
}
.content-table {
  width: 100%;
  border-collapse: collapse;
  background: #fff;
}
.content-table th, .content-table td {
  border: none;
  padding: 12px 10px;
  text-align: left;
  font-size: 15px;
  vertical-align: middle;
}
.content-table th {
  color: #a68c4a;
  font-weight: 700;
  background: #faf7ef;
  border-bottom: 2px solid #e0e0e0;
}
.industry-label {
  color: #b48c2c;
  font-size: 13px;
  font-weight: 600;
}
/* 新的状态样式（贴近设计图的小胶囊/Chip） */
.chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  border-radius: 999px;
  font-size: 13px;
  font-weight: 700;
  line-height: 1;
  border: 1px solid transparent;
}
.chip__dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: currentColor;
  box-shadow: 0 0 0 2px #fff inset;
}
.chip__text {
  white-space: nowrap;
}
.chip--success {
  color: #1f8a4c;
  background: #e9f7ef;
  border-color: #bfe7d3;
}
.chip--warning {
  color: #c28a00;
  background: #fff6e0;
  border-color: #ffe2a6;
}
.chip--neutral {
  color: #6b7280;
  background: #f3f4f6;
  border-color: #e5e7eb;
}

/* 新增：对应五个阶段的专用颜色方案 */
.chip--draft { /* Draft Proposal */
  color: #6b4eff;
  background: #f0edff;
  border-color: #dcd5ff;
}
.chip--review { /* Review */
  color: #2f5bd3;
  background: #eaf1ff;
  border-color: #cfe0ff;
}
.chip--comment { /* Public Comment */
  color: #0f9d58;
  background: #e7f6ef;
  border-color: #c7ead8;
}
.chip--ballot { /* Ballot & Approval */
  color: #c05621;
  background: #fff1e8;
  border-color: #ffd7c2;
}
.chip--final { /* Final Publication */
  color: #0b8f9b;
  background: #e6f8fa;
  border-color: #c6eef2;
}
.access-label {
  display: inline-block;
  padding: 2px 14px;
  border-radius: 16px;
  font-size: 13px;
  font-weight: 600;
}
.access-free {
  background: #e6efc7;
  color: #7a9c2e;
  border: 1px solid #c7e2b2;
}
.access-paid {
  background: #e0e0e0;
  color: #888;
  border: 1px solid #ccc;
}
/* Actions 列样式 */
.actions-header {
  text-align: center !important;
  min-width: 180px;
}

.actions-cell {
  padding: 8px 10px !important;
}

.actions-container {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
  justify-content: center;
}

.action-link {
  color: #205120;
  text-decoration: none;
  font-size: 14px;
  font-weight: 500;
  padding: 4px 8px;
  border: 1px solid #ddd;
  border-radius: 4px;
  background: #fff;
  cursor: pointer;
  transition: all 0.2s ease;
  outline: none;
  min-width: 50px;
  text-align: center;
}

.action-link:hover {
  background: #f8f9fa;
  border-color: #205120;
  color: #205120;
}

.action-link:focus {
  outline: 2px solid rgba(32, 81, 32, 0.3);
  outline-offset: 1px;
}

/* View 链接 */
.view-link {
  color: #205120;
}

.view-link:hover {
  background: #e8f5e8;
  border-color: #205120;
}

/* Edit 链接 */
.edit-link {
  color: #856404;
  border-color: #ffeaa7;
}

.edit-link:hover {
  background: #fff3cd;
  border-color: #856404;
  color: #856404;
}

/* Download 链接 */
.download-link {
  color: #155724;
  border-color: #c3e6cb;
}

.download-link:hover:not(:disabled) {
  background: #d4edda;
  border-color: #155724;
  color: #155724;
}

.download-link.downloading {
  color: #6c757d;
  border-color: #dee2e6;
  background: #f8f9fa;
  cursor: not-allowed;
}

.download-link:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Delete 链接 */
.delete-link {
  color: #721c24;
  border-color: #f5c6cb;
}

.delete-link:hover:not(:disabled) {
  background: #f8d7da;
  border-color: #721c24;
  color: #721c24;
}

.delete-link.deleting {
  color: #6c757d;
  border-color: #dee2e6;
  background: #f8f9fa;
  cursor: not-allowed;
}

.delete-link:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* 加载动画样式 */
.loading-spinner-small {
  width: 12px;
  height: 12px;
  border: 2px solid #dee2e6;
  border-top: 2px solid #6c757d;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  display: inline-block;
  margin-right: 4px;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .actions-container {
    flex-direction: column;
    gap: 4px;
  }
  
  .action-link {
    width: 100%;
    min-width: auto;
    padding: 6px 10px;
    font-size: 13px;
  }
}
.pagination-bar {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 4px;
  margin: 18px 24px 0 0;
}
.page-btn {
  background: #fff;
  color: #205120;
  border: 1.2px solid #205120;
  border-radius: 4px;
  padding: 4px 12px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  margin: 0 1px;
}
.page-btn.active, .page-btn:hover {
  background: #205120;
  color: #fff;
}
.page-ellipsis {
  color: #888;
  font-size: 15px;
  margin: 0 2px;
}

.top-bar {
  display: flex;
  justify-content: flex-end;
  align-items: center;
  padding: 8px 24px;
  background: #fff;
}

.user-actions {
  display: flex;
  align-items: center;
  gap: 16px;
}

.content-btn {
  background: #205120;
  color: #fff;
  font-weight: bold;
  border: none;
  border-radius: 8px;
  padding: 8px 18px;
  cursor: pointer;
}

.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  object-fit: cover;
}

.user-name {
  color: #205120;
  font-weight: 500;
}
/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.18);
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
}
.modal-dialog {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 16px #0002;
  width: 480px;
  max-width: 96vw;
  padding: 0;
  overflow: hidden;
}
.access-modal {
  width: 520px;
}
.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 18px 24px 10px 24px;
  border-bottom: 1px solid #eee;
}
.modal-title {
  font-size: 20px;
  font-weight: bold;
}
.title-icon {
  margin-right: 6px;
}
.modal-close {
  font-size: 22px;
  cursor: pointer;
  color: #888;
}
.modal-body {
  padding: 24px 24px 0 24px;
}
.access-subtitle {
  color: #555;
  font-size: 14px;
  margin-bottom: 12px;
}
.form-group {
  margin-bottom: 22px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
  color: #333;
}

.modal-input {
  width: 95%;
  padding: 10px 12px;
  border: 1.5px solid #ddd;
  border-radius: 6px;
  font-size: 14px;
  background: #fff;
  transition: border-color 0.2s ease;
  outline: none;
}
.input-with-icon {
  position: relative;
  display: flex;
  align-items: center;
}
.left-icon {
  position: absolute;
  left: 10px;
  color: #777;
  font-size: 14px;
}
.input-with-icon .modal-input {
  padding-left: 34px;
  width: 100%;
}
.toggle-visibility {
  position: absolute;
  right: 8px;
  background: transparent;
  border: none;
  color: #205120;
  cursor: pointer;
  font-weight: 600;
}
.error-text {
  color: #b00020;
  margin-top: 8px;
  font-size: 13px;
}

.modal-input:focus {
  border-color: #205120;
  box-shadow: 0 0 0 2px rgba(32, 81, 32, 0.1);
}

.modal-input::placeholder {
  color: #999;
  font-style: italic;
}
.file-upload-area {
  border: 1.5px dashed #bbb;
  border-radius: 8px;
  padding: 28px 0;
  text-align: center;
  background: #fafbfc;
  cursor: pointer;
}
.upload-placeholder {
  color: #888;
}
.upload-icon {
  font-size: 32px;
  margin-bottom: 8px;
}
.upload-text {
  font-size: 15px;
  margin-bottom: 4px;
}
.upload-hint {
  font-size: 13px;
  color: #aaa;
}
.file-info {
  display: flex;
  align-items: center;
  gap: 12px;
  justify-content: center;
}
.file-icon {
  font-size: 22px;
}
.file-details {
  text-align: left;
}
.file-name {
  font-size: 15px;
  font-weight: 600;
}
.file-size {
  font-size: 13px;
  color: #888;
}
.remove-file-btn {
  background: #eee;
  border: none;
  border-radius: 50%;
  width: 24px;
  height: 24px;
  font-size: 16px;
  cursor: pointer;
  color: #888;
}
.modal-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  padding: 18px 24px 18px 24px;
  border-top: 1px solid #eee;
}
.save-btn {
  background: #205120;
  color: #fff;
  font-size: 15px;
  border: none;
  border-radius: 5px;
  padding: 7px 22px;
  cursor: pointer;
  font-weight: 600;
}
.cancel-btn {
  background: #fff;
  color: #205120;
  border: 1.2px solid #205120;
  font-size: 15px;
  border-radius: 5px;
  padding: 7px 22px;
  cursor: pointer;
  font-weight: 600;
}
.edit-loading-tip {
  display: inline-flex;
  align-items: center;
  margin-left: 18px;
  color: #236a3a;
  font-size: 16px;
  font-weight: 500;
  letter-spacing: 0.5px;
  background: #f6fbf7;
  border-radius: 8px;
  padding: 6px 18px;
  box-shadow: 0 2px 8px #236a3a11;
  border: 1.5px solid #e0f2e9;
}
.loading-spinner {
  width: 18px;
  height: 18px;
  border: 3px solid #b2dfc7;
  border-top: 3px solid #236a3a;
  border-radius: 50%;
  margin-right: 10px;
  animation: spin 1s linear infinite;
}
@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 欢迎弹窗样式 */
.welcome-modal-overlay {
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

.welcome-modal {
  background: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;
  max-width: 500px;
  width: 90%;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  animation: slideIn 0.4s ease-out;
}

.welcome-content {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.welcome-icon {
  font-size: 60px;
  margin-bottom: 10px;
  animation: bounce 1s ease-in-out;
}

.welcome-title {
  color: #205120;
  font-size: 28px;
  font-weight: bold;
  margin: 0;
  line-height: 1.3;
}

.welcome-subtitle {
  color: #666;
  font-size: 16px;
  margin: 0;
  font-style: italic;
}

.welcome-btn {
  background: linear-gradient(135deg, #205120 0%, #388e3c 100%);
  color: white;
  border: none;
  border-radius: 12px;
  padding: 15px 30px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 4px 15px rgba(32, 81, 32, 0.3);
  margin-top: 10px;
}

.welcome-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 20px rgba(32, 81, 32, 0.4);
  background: linear-gradient(135deg, #388e3c 0%, #205120 100%);
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

@keyframes slideIn {
  from { 
    opacity: 0;
    transform: translateY(-50px) scale(0.9);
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
    transform: translateY(-10px);
  }
  60% {
    transform: translateY(-5px);
  }
}
</style> 
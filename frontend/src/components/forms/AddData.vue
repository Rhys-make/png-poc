<template>
  <div class="layout-container">
    <Sidebar @change-view="handleSidebarChange" />
    <div class="main-content">
      <div class="add-bg">
        <div class="add-card">
          <div class="card-header">
            <div class="header-icon">📤</div>
            <h3 class="section-title">Upload New Content</h3>
            <div class="header-desc">Add your documents to the library</div>
          </div>
          <form class="add-form" @submit.prevent="handleAdd">
            <div class="form-row">
              <div class="form-group">
                <label for="access">
                  <span class="label-icon">🔒</span>
                  Access Level
                </label>
                <div class="select-wrapper">
                  <select id="access" v-model="form.access">
                                      <option value="Free">🆓 Free</option>
                  <option value="Paid">🔒 Paid</option>
                  </select>
                  <span class="select-arrow">▼</span>
                </div>
              </div>
            </div>
            
            <!-- file name input 区域 -->
            <div class="form-row">
              <div class="form-group">
                <label for="filename">
                  <span class="label-icon">📝</span>
                  File Name
                </label>
                <input 
                  type="text" 
                  id="filename" 
                  v-model="form.filename" 
                  placeholder="Please enter the file name."
                  class="form-input"
                />
              </div>
            </div>
            
            <!-- file upload 区域 -->
            <div class="form-row">
              <div class="form-group file-upload-group">
                <label for="file">
                  <span class="label-icon">📁</span>
                  File Upload
                </label>
                <div class="file-upload-area" @click="triggerFileInput" @drop="handleFileDrop" @dragover.prevent @dragenter.prevent>
                  <input 
                    ref="fileInput"
                    type="file"
                    id="file"
                    @change="handleFileSelect"
                    accept=".pdf,.doc,.docx,.txt,.jpg,.jpeg,.png"
                    style="display: none;"
                  />
                  <div v-if="!selectedFile" class="upload-placeholder">
                    <div class="upload-icon">📤</div>
                    <div class="upload-text">Click to select a file or drag a file here</div>
                    <div class="upload-hint">
                      <span class="format-badge">PDF</span>
                      <span class="format-badge">DOCX</span>
                      <span class="format-badge">TXT</span>
                    </div>
                  </div>
                  <div v-else class="file-info">
                    <div class="file-icon">📄</div>
                    <div class="file-details">
                      <div class="file-name">{{ selectedFile.name }}</div>
                      <div class="file-size">{{ formatFileSize(selectedFile.size) }}</div>
                    </div>
                    <button type="button" class="remove-file-btn" @click.stop="removeFile">
                      <span class="remove-icon">×</span>
                    </button>
                  </div>
                </div>
              </div>
            </div>
            
            <div class="form-actions">
                      <div class="loading-container-inline" v-if="uploading">
          <div class="loading-spinner"></div>
          <span class="loading-text-small">Uploading, please wait...</span>
        </div>
              <button type="submit" class="add-btn" :disabled="!selectedFile || uploading">
                <span class="btn-icon">📤</span>
                <span class="btn-text">Upload Content</span>
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
    
    <!-- 分类结果弹窗 -->
    <div v-if="showDialog" class="modal-overlay">
      <div class="modal-dialog">
        <div class="modal-header">
          <span class="modal-title">Upload Success</span>
          <span class="modal-close" @click="closeClassificationDialog">×</span>
        </div>
        <div class="modal-body">
          <div class="success-icon">✅</div>
          <div class="success-message">File uploaded successfully!</div>
          <div class="classification-info">
            <div class="info-item">
              <span class="info-label">Classification:</span>
              <span v-if="!showClassificationEdit" class="info-value">{{ classificationData?.classification || 'N/A' }}</span>
              <input 
                v-else
                v-model="editingClassification" 
                class="classification-input"
                placeholder="Enter new classification"
                @keyup.enter="updateClassification"
              />
            </div>
            <div class="info-item">
              <span class="info-label">Filename:</span>
              <span class="info-value">{{ classificationData?.filename || 'N/A' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Access Level:</span>
              <span class="info-value">{{ classificationData?.access || 'N/A' }}</span>
            </div>
            <div class="info-item">
              <span class="info-label">Upload Time:</span>
              <span class="info-value">{{ classificationData?.upload_time || 'N/A' }}</span>
            </div>
          </div>
        </div>
                 <div class="modal-footer">
           <button v-if="!showClassificationEdit" class="modal-btn edit-btn" @click="startEditClassification">
             Fill in the category yourself!
           </button>
           <button v-if="!showClassificationEdit" class="modal-btn confirm-btn" @click="closeClassificationDialog">
             Continue
           </button>
           <div v-else class="edit-actions">
             <button class="modal-btn save-btn" @click="updateClassification" :disabled="updatingClassification">
               {{ updatingClassification ? 'Updating...' : 'Save' }}
             </button>
             <button class="modal-btn cancel-btn" @click="cancelEditClassification">
               Cancel
             </button>
           </div>
         </div>
      </div>
    </div>
  </div>
</template>

<script>
import Sidebar from '../common/Sidebar.vue'
import { API_BASE_URL, API_ENDPOINTS, authenticatedFetch } from '../../config/api.js'
export default {
  name: 'AddData',
  data() {
    return {
      form: {
        access: 'Free',
        filename: '',
      },
      selectedFile: null,
      uploading: false,
      showDialog: false,
      classificationData: null,
      showClassificationEdit: false,
      editingClassification: '',
      updatingClassification: false
    }
  },
  methods: {
    async handleAdd() {
      if (!this.selectedFile) {
        alert('Please select a file');
        return;
      }
      
      if (!this.form.filename.trim()) {
        alert('Please enter a file name');
        return;
      }
      
      this.uploading = true;
      const formData = new FormData();
      formData.append('file', this.selectedFile);
      formData.append('access', this.form.access);
      formData.append('custom_filename', this.form.filename.trim());
      try {
        const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.UPLOAD_DOCUMENT}`, {
          method: 'POST',
          body: formData
        });
        const data = await response.json();
        if (data.code === 200) {
          // 显示分类结果弹窗
          this.showClassificationDialog(data.data);
        } else {
          alert(data.message || 'Upload failed.');
        }
      } catch (e) {
        alert('Network error, upload failed.');
      } finally {
        this.uploading = false;
      }
    },
    resetForm() {
      this.form = { 
        access: 'Free',
        filename: ''
      };
      this.selectedFile = null;
    },
    triggerFileInput() {
      this.$refs.fileInput.click();
    },
    handleFileSelect(event) {
      const file = event.target.files[0];
      if (file) {
        this.selectedFile = file;
      }
    },
    handleFileDrop(event) {
      event.preventDefault();
      const files = event.dataTransfer.files;
      if (files.length > 0) {
        this.selectedFile = files[0];
      }
    },
    removeFile() {
      this.selectedFile = null;
      this.$refs.fileInput.value = '';
    },
    showClassificationDialog(data) {
      this.classificationData = data;
      this.showDialog = true;
    },
         closeClassificationDialog() {
       this.showDialog = false;
       this.classificationData = null;
       this.showClassificationEdit = false;
       this.editingClassification = '';
       this.updatingClassification = false;
       this.resetForm();
       // 通过路由跳转到内容列表页面
       this.$router.push('/content');
     },
    startEditClassification() {
      this.showClassificationEdit = true;
      this.editingClassification = this.classificationData?.classification || '';
    },
    cancelEditClassification() {
      this.showClassificationEdit = false;
      this.editingClassification = '';
    },
    async updateClassification() {
      if (!this.editingClassification.trim()) {
        alert('Please enter a classification');
        return;
      }
      
      this.updatingClassification = true;
      
      try {
        // 首先通过文件名查询获取文档ID
        const queryResponse = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.SELECT_DOCUMENTS}?filename=${encodeURIComponent(this.classificationData.filename)}`, {
          method: 'GET'
        });
        
        const queryData = await queryResponse.json();
        console.log('Query response:', queryData);
        
        if (queryData.code !== 200 || !queryData.data || queryData.data.length === 0) {
          alert('Failed to find document. Please try again.');
          return;
        }
        
        // 获取文档ID
        const documentId = queryData.data[0].id;
        console.log('Found document ID:', documentId);
        
        const formData = new FormData();
        formData.append('classification', this.editingClassification.trim());
        
        console.log('Updating classification for document ID:', documentId);
        console.log('New classification:', this.editingClassification.trim());
        
        const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.UPDATE_CLASSIFICATION}/${documentId}/classification`, {
          method: 'PATCH',
          body: formData
        });
        
        const data = await response.json();
        console.log('Response from server:', data);
        
        if (data.code === 200) {
          // 更新本地数据
          this.classificationData.classification = this.editingClassification.trim();
          this.showClassificationEdit = false;
          alert('Classification updated successfully!');
        } else {
          alert(data.message || 'Failed to update classification');
        }
      } catch (error) {
        console.error('Network error:', error);
        alert('Network error, failed to update classification');
      } finally {
        this.updatingClassification = false;
      }
    },
    formatFileSize(bytes) {
      if (bytes === 0) return '0 Bytes';
      const k = 1024;
      const sizes = ['Bytes', 'KB', 'MB', 'GB'];
      const i = Math.floor(Math.log(bytes) / Math.log(k));
      return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    },
    handleSidebarChange(view) {
      this.$emit('change-view', view)
    }
  }
}
</script>

<style scoped>
.layout-container {
  display: flex;
  min-height: 100vh;
  background: #f5f5f5;
}
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.add-bg {
  padding: 24px;
}
.add-header {
  background: #fff;
  border-bottom: 1.5px solid #e0e0e0;
  padding: 32px 0 0 0;
  display: flex;
  align-items: center;
  gap: 18px;
  margin-left: 60px;
}
.add-title {
  font-size: 1.6rem;
  font-weight: bold;
  color: #222;
}
.back-btn {
  background: #e0e0e0;
  color: #205120;
  font-size: 16px;
  font-weight: 600;
  border: none;
  border-radius: 6px;
  padding: 8px 18px;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
}
.back-btn:hover {
  background: #205120;
  color: #fff;
}
.add-card {
  max-width: 1100px;
  margin: 32px auto 0 auto;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 20px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1);
  padding: 32px 40px 32px 40px;
  border: 1px solid rgba(226, 232, 240, 0.8);
  transition: all 0.3s ease;
}

.add-card:hover {
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}
.card-header {
  text-align: center;
  margin-bottom: 32px;
  padding-bottom: 24px;
  border-bottom: 1px solid rgba(34, 197, 94, 0.2);
}

.header-icon {
  font-size: 48px;
  margin-bottom: 16px;
  filter: drop-shadow(0 4px 8px rgba(0, 0, 0, 0.1));
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

.section-title {
  font-size: 24px;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
}

.header-desc {
  font-size: 16px;
  color: #6b7280;
  font-weight: 400;
}
.add-form {
  display: flex;
  flex-direction: column;
  gap: 0;
}
.form-row {
  display: flex;
  gap: 24px;
  margin-bottom: 18px;
}
.form-group {
  display: flex;
  flex-direction: column;
  flex: 1;
}
label {
  margin-bottom: 12px;
  color: #374151;
  font-size: 16px;
  font-weight: 600;
  display: flex;
  align-items: center;
  gap: 8px;
}

.label-icon {
  font-size: 18px;
  opacity: 0.8;
}
.select-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}

.select-wrapper select {
  width: 100%;
  padding: 12px 16px;
  border: 2px solid rgba(34, 197, 94, 0.2);
  border-radius: 12px;
  font-size: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  transition: all 0.3s ease;
  outline: none;
  appearance: none;
  cursor: pointer;
}

.select-wrapper select:focus {
  border-color: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.1);
  background: #ffffff;
}

.select-arrow {
  position: absolute;
  right: 16px;
  font-size: 12px;
  color: #6b7280;
  pointer-events: none;
  transition: color 0.3s ease;
}

.select-wrapper select:focus + .select-arrow {
  color: #22c55e;
}

/* 输入框样式 */
.form-input {
  width: 97%;
  padding: 12px 16px;
  border: 2px solid rgba(34, 197, 94, 0.2);
  border-radius: 12px;
  font-size: 16px;
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  transition: all 0.3s ease;
  outline: none;
  color: #374151;
}

.form-input:focus {
  border-color: #22c55e;
  box-shadow: 0 0 0 3px rgba(34, 197, 94, 0.1);
  background: #ffffff;
}

.form-input::placeholder {
  color: #9ca3af;
  font-style: italic;
}

/* file upload 样式 */
.file-upload-area {
  border: 2px dashed rgba(34, 197, 94, 0.3);
  border-radius: 16px;
  padding: 48px 24px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: linear-gradient(135deg, #f0fdf4 0%, #ecfdf5 100%);
  min-height: 160px;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
  overflow: hidden;
}

.file-upload-area::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(135deg, rgba(34, 197, 94, 0.05) 0%, rgba(16, 185, 129, 0.05) 100%);
  opacity: 0;
  transition: opacity 0.3s ease;
}

.file-upload-area:hover {
  border-color: #22c55e;
  background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(34, 197, 94, 0.15);
}

.file-upload-area:hover::before {
  opacity: 1;
}
.upload-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  position: relative;
  z-index: 1;
}

.upload-icon {
  font-size: 48px;
  color: #22c55e;
  filter: drop-shadow(0 4px 8px rgba(34, 197, 94, 0.2));
  animation: bounce 2s infinite;
}

@keyframes bounce {
  0%, 20%, 50%, 80%, 100% { transform: translateY(0); }
  40% { transform: translateY(-8px); }
  60% { transform: translateY(-4px); }
}

.upload-text {
  font-size: 18px;
  color: #1f2937;
  font-weight: 600;
  margin-bottom: 8px;
}

.upload-hint {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: center;
}

.format-badge {
  background: linear-gradient(135deg, #e0e7ff 0%, #c7d2fe 100%);
  color: #3730a3;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  border: 1px solid rgba(99, 102, 241, 0.3);
  transition: all 0.3s ease;
}

.format-badge:hover {
  background: linear-gradient(135deg, #c7d2fe 0%, #818cf8 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.3);
}
.file-info {
  display: flex;
  align-items: center;
  gap: 16px;
  width: 100%;
  padding: 20px;
  background: linear-gradient(135deg, #ecfdf5 0%, #d1fae5 100%);
  border-radius: 12px;
  border: 1px solid rgba(34, 197, 94, 0.3);
  box-shadow: 0 4px 16px rgba(34, 197, 94, 0.1);
  animation: slideInUp 0.6s ease forwards;
}

@keyframes slideInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
.file-icon {
  font-size: 24px;
  color: #205120;
}
.file-details {
  flex: 1;
  text-align: left;
}
.file-name {
  font-size: 14px;
  font-weight: 600;
  color: #205120;
  margin-bottom: 2px;
}
.file-size {
  font-size: 12px;
  color: #666;
}
.remove-file-btn {
  background: linear-gradient(135deg, #ef4444 0%, #dc2626 100%);
  color: white;
  border: none;
  border-radius: 50%;
  width: 32px;
  height: 32px;
  font-size: 18px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.3s ease;
  box-shadow: 0 4px 12px rgba(239, 68, 68, 0.3);
}

.remove-file-btn:hover {
  background: linear-gradient(135deg, #dc2626 0%, #b91c1c 100%);
  transform: translateY(-1px);
  box-shadow: 0 6px 16px rgba(239, 68, 68, 0.4);
}

.remove-icon {
  font-weight: bold;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.1));
}

.form-actions {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 24px;
  margin-top: 32px;
  padding-top: 24px;
  border-top: 1px solid rgba(226, 232, 240, 0.6);
}

.upload-status {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #059669;
  font-weight: 600;
  font-size: 16px;
}

.loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid #d1fae5;
  border-top: 2px solid #059669;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.status-text {
  color: #059669;
  font-weight: 600;
}

.add-btn {
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
  color: #fff;
  font-size: 16px;
  font-weight: 700;
  border: none;
  border-radius: 12px;
  padding: 14px 32px;
  cursor: pointer;
  transition: all 0.3s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 4px 16px rgba(34, 197, 94, 0.3);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.add-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(34, 197, 94, 0.4);
}

.add-btn:disabled {
  background: linear-gradient(135deg, #9ca3af 0%, #6b7280 100%);
  cursor: not-allowed;
  transform: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  opacity: 0.7;
}

.btn-icon {
  font-size: 18px;
  filter: drop-shadow(0 1px 2px rgba(0, 0, 0, 0.1));
}

.btn-text {
  font-weight: 600;
}
.reset-btn {
  background: #888;
  color: #fff;
  font-size: 16px;
  font-weight: 700;
  border: none;
  border-radius: 6px;
  padding: 10px 28px;
  cursor: pointer;
  transition: background 0.2s;
}
.reset-btn:hover {
  background: #205120;
}
@media (max-width: 900px) {
  .add-card {
    padding: 20px 16px;
    margin: 16px;
  }
  .form-row {
    flex-direction: column;
    gap: 16px;
  }
  .file-upload-area {
    padding: 30px 6px;
  }
}

/* 弹窗样式 */
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
}

.modal-dialog {
  background: #fff;
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  width: 480px;
  max-width: 90vw;
  overflow: hidden;
  animation: modalSlideIn 0.3s ease-out;
}

@keyframes modalSlideIn {
  from {
    opacity: 0;
    transform: translateY(-20px) scale(0.95);
  }
  to {
    opacity: 1;
    transform: translateY(0) scale(1);
  }
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 24px 24px 16px 24px;
  border-bottom: 1px solid #e5e7eb;
}

.modal-title {
  font-size: 20px;
  font-weight: 700;
  color: #111827;
}

.modal-close {
  font-size: 24px;
  cursor: pointer;
  color: #6b7280;
  transition: color 0.2s;
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
}

.modal-close:hover {
  color: #374151;
  background: #f3f4f6;
}

.modal-body {
  padding: 24px;
  text-align: center;
}

.success-icon {
  font-size: 48px;
  margin-bottom: 16px;
  animation: successPulse 0.6s ease-out;
}

@keyframes successPulse {
  0% { transform: scale(0.8); opacity: 0.5; }
  50% { transform: scale(1.1); }
  100% { transform: scale(1); opacity: 1; }
}

.success-message {
  font-size: 18px;
  font-weight: 600;
  color: #059669;
  margin-bottom: 24px;
}

.classification-info {
  background: #f8fafc;
  border-radius: 12px;
  padding: 20px;
  margin-top: 16px;
  text-align: left;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 0;
  border-bottom: 1px solid #e5e7eb;
}

.info-item:last-child {
  border-bottom: none;
}

.info-label {
  font-weight: 600;
  color: #374151;
  font-size: 14px;
}

.info-value {
  color: #059669;
  font-weight: 600;
  font-size: 14px;
}

.modal-footer {
  display: flex;
  justify-content: center;
  padding: 20px 24px 24px 24px;
  border-top: 1px solid #e5e7eb;
}

.modal-btn {
  padding: 12px 32px;
  border-radius: 8px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
  border: none;
}

.confirm-btn {
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
  color: #fff;
}

.confirm-btn:hover {
  background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

.edit-btn {
  background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%);
  color: #fff;
  margin-right: 12px;
}

.edit-btn:hover {
  background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(59, 130, 246, 0.3);
}

.edit-actions {
  display: flex;
  gap: 8px;
}

.save-btn {
  background: linear-gradient(135deg, #22c55e 0%, #16a34a 100%);
  color: #fff;
}

.save-btn:hover:not(:disabled) {
  background: linear-gradient(135deg, #16a34a 0%, #15803d 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(34, 197, 94, 0.3);
}

.save-btn:disabled {
  background: linear-gradient(135deg, #9ca3af 0%, #6b7280 100%);
  cursor: not-allowed;
  transform: none;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  opacity: 0.7;
}

.cancel-btn {
  background: linear-gradient(135deg, #6b7280 0%, #4b5563 100%);
  color: #fff;
}

.cancel-btn:hover {
  background: linear-gradient(135deg, #4b5563 0%, #374151 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(107, 114, 128, 0.3);
}

.classification-input {
  width: 100%;
  padding: 8px 12px;
  border: 2px solid rgba(59, 130, 246, 0.3);
  border-radius: 8px;
  font-size: 14px;
  background: #ffffff;
  transition: all 0.3s ease;
  outline: none;
  color: #374151;
}

.classification-input:focus {
  border-color: #3b82f6;
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

.classification-input::placeholder {
  color: #9ca3af;
  font-style: italic;
}
</style> 
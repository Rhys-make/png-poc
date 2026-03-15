<template>
  <div class="search-page-layout">
    <div class="sidebar-wrapper" :class="{ disabled: loading }">
      <Sidebar />
    </div>
    <div class="search-main-content">
      <div class="search-container">
        <div class="search-header">
          <div class="search-title">Intelligent Document Search</div>
        </div>
        <div class="search-box">
          <input v-model="searchQuery" placeholder="Please enter keywords..." class="search-input" @keyup.enter="doSearch" />
          <button class="search-btn" @click="doSearch" :disabled="loading">
            <span v-if="loading" class="search-btn-icon loading-spinner">⏳</span>
            <span v-else class="search-btn-icon">🔍</span>
            {{ loading ? 'Searching...' : 'search' }}
          </button>
        </div>
        <transition name="fade">
          <div v-if="errorMsg" class="search-error"><span class="error-icon">❗</span>{{ errorMsg }}</div>
        </transition>
        <div v-if="loading" class="search-loading">
          <div class="loading-spinner-large"></div>
          <div class="loading-text">Searching in progress, please do not click other buttons...</div>
        </div>
        <div v-if="searchResults.length" class="results-list">
          <div class="search-result-item" v-for="item in searchResults" :key="item.id">
            <div class="result-header">
              <span class="file-icon">📄</span>
              <b class="file-name">{{ item.filename }}</b>
            </div>
            <div class="result-tags">
              <span class="tag tag-class">classification：{{ item.classification }}</span>
              <span class="tag tag-access" :class="item.access === 'Free' ? 'free' : 'paid'">
                {{ item.access === 'Free' ? 'Free' : 'Paid' }}
              </span>
            </div>
            <div class="result-meta">
              <span class="meta-label">Username：</span><span class="meta-value">{{ item.username }}</span>
            </div>
            <div class="result-meta">
              <span class="meta-label">Upload Time：</span><span class="meta-value">{{ formatTime(item.upload_time) }}</span>
            </div>
            <div class="result-actions">
              <button class="download-btn" @click="downloadFile(item.filename)">
                <span class="download-icon">⬇️</span> Download
              </button>
            </div>
          </div>
        </div>
        <div v-else-if="!loading && !errorMsg" class="empty-state">
          <div class="empty-illustration">
            <svg width="96" height="96" viewBox="0 0 64 64" fill="none"><circle cx="30" cy="30" r="18" stroke="#b2bec3" stroke-width="3" fill="#f6fbff"/><rect x="44" y="44" width="12" height="4" rx="2" transform="rotate(45 44 44)" fill="#b2bec3"/></svg>
          </div>
          <div class="empty-title">No results found</div>
          <div class="empty-hints">
            <span class="hint-chip">Try different keywords</span>
            <span class="hint-chip">Check spelling</span>
            <span class="hint-chip">Use shorter phrases</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onBeforeUnmount } from 'vue'
import Sidebar from './Sidebar.vue'
import { API_BASE_URL, API_ENDPOINTS, authenticatedFetch } from '../../config/api.js'

const searchQuery = ref('')
const searchResults = ref([])
const loading = ref(false)
const errorMsg = ref('')

function setGlobalInteractionDisabled(isDisabled) {
  const appEl = document.getElementById('app')
  if (!appEl) return
  if (isDisabled) {
    appEl.classList.add('disable-interactions')
  } else {
    appEl.classList.remove('disable-interactions')
  }
}

onBeforeUnmount(() => setGlobalInteractionDisabled(false))

function formatTime(str) {
  if (!str) return ''
  // 只取日期和时分秒
  const d = new Date(str)
  if (isNaN(d)) return str
  return `${d.getFullYear()}-${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`
}

async function doSearch() {
  if (!searchQuery.value.trim()) {
    errorMsg.value = 'Please enter keywords!';
    return;
  }
  errorMsg.value = '';
  loading.value = true;
  setGlobalInteractionDisabled(true)
  searchResults.value = [];
  try {
    const res = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.SEARCH_DOCUMENTS}`, {
      method: 'POST',
      body: JSON.stringify(searchQuery.value)
    });
    const data = await res.json();
    if (data.code === 200) {
      searchResults.value = data.data || [];
    } else {
      errorMsg.value = data.message || 'Search failed';
    }
  } catch (e) {
    errorMsg.value = 'Network error, search failed.';
  } finally {
    loading.value = false;
    setGlobalInteractionDisabled(false)
  }
}

async function downloadFile(filename) {
  try {
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.DOWNLOAD}?filename=${encodeURIComponent(filename)}`, {
      method: 'GET',
      skipJsonParse: true // 跳过JSON解析，直接返回response
    });
    
    if (response.ok) {
      // 创建下载链接
      const blob = await response.blob();
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = filename;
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
  }
}
</script>

<style scoped>
.search-page-layout {
  display: flex;
  min-height: 100vh;
  background: #f7f7f7;
}
.search-main-content {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
}
.search-container {
  width: 90%;
  max-width: 1200px;
  margin: 20px auto;
  padding: 40px 40px 50px 40px;
  background: #fff;
  border-radius: 28px;
  box-shadow: 0 12px 48px #0002;
  display: flex;
  flex-direction: column;
  align-items: center;
  min-height: 80vh;
}
.search-header { text-align:center; margin-bottom: 18px; }
.search-title { font-size: 28px; font-weight: 900; color:#205120; letter-spacing: .5px; }
.search-subtitle { color:#8c8c8c; margin-top:6px; font-size:14px; }
.search-box {
  width: 80%;
  max-width: 800px;
  display: flex;
  gap: 16px;
  margin-bottom: 28px;
  justify-content: center;
}
.search-input {
  flex: 1;
  min-width: 0;
  padding: 16px 22px;
  border: 2.5px solid #236a3a;
  border-radius: 18px;
  font-size: 20px;
  background: #f6fbff;
  color: #222;
  outline: none;
  box-shadow: 0 2px 8px #236a3a11;
  transition: border-color 0.2s, box-shadow 0.2s;
}
.search-input:focus {
  border-color: #3bb54a;
  box-shadow: 0 0 0 3px #3bb54a22;
  background: #fff;
}
.search-btn {
  background: linear-gradient(90deg, #236a3a 0%, #3bb54a 100%);
  color: #fff;
  font-size: 20px;
  font-weight: bold;
  border: none;
  border-radius: 18px;
  padding: 0 28px;
  min-width: 110px;
  height: 52px;
  cursor: pointer;
  box-shadow: 0 2px 8px #236a3a11;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  transition: background 0.2s, transform 0.15s;
}
.search-btn:hover:not(:disabled) {
  background: linear-gradient(90deg, #1e5631 0%, #2ecc71 100%);
  transform: translateY(-2px) scale(1.04);
}

.search-btn:disabled {
  background: linear-gradient(90deg, #bdc3c7 0%, #95a5a6 100%);
  cursor: not-allowed;
  transform: none;
  opacity: 0.7;
}
.search-btn-icon {
  font-size: 22px;
}
.search-error {
  color: #e74c3c;
  background: #fff3f3;
  border: 1.5px solid #ffd6d6;
  border-radius: 10px;
  padding: 10px 20px;
  margin-bottom: 14px;
  font-size: 17px;
  display: flex;
  align-items: center;
  gap: 8px;
}
.error-icon {
  font-size: 20px;
}
.search-loading {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding: 24px;
  background: linear-gradient(135deg, #e8f5e8 0%, #d4edda 100%);
  border: 2px solid #28a745;
  border-radius: 16px;
  box-shadow: 0 4px 16px rgba(40, 167, 69, 0.15);
  animation: slideInUp 0.4s ease-out;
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

.loading-spinner-large {
  width: 32px;
  height: 32px;
  border: 3px solid #e8f5e8;
  border-top: 3px solid #28a745;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.loading-spinner {
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.loading-text {
  color: #155724;
  font-size: 16px;
  font-weight: 600;
  letter-spacing: 0.5px;
}
.results-list {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
}
.search-result-item {
  width: 90%;
  max-width: 900px;
  margin-left: auto;
  margin-right: auto;
  background: #f8fff8;
  border: 1.5px solid #e0f2e9;
  border-radius: 18px;
  box-shadow: 0 2px 12px #236a3a0a;
  padding: 22px 28px 18px 28px;
  margin-bottom: 22px;
  color: #1e5631;
  font-size: 17px;
  transition: box-shadow 0.2s;
}
.search-result-item:hover {
  box-shadow: 0 8px 32px #236a3a22;
}
.result-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 10px;
}
.file-icon {
  font-size: 26px;
}
.file-name {
  color: #236a3a;
}
.result-tags {
  display: flex;
  gap: 14px;
  margin-bottom: 8px;
}
.tag {
  display: inline-block;
  padding: 4px 14px;
  border-radius: 10px;
  font-size: 15px;
  background: #eafaf1;
  color: #236a3a;
  font-weight: 500;
}
.tag-access.free {
  background: #eafaf1;
  color: #1e5631;
}
.tag-access.paid {
  background: #fff6e0;
  color: #e67e22;
}
.result-meta {
  font-size: 16px;
  color: #666;
  margin-bottom: 4px;
}
.meta-label {
  color: #999;
}
.result-actions {
  margin-top: 12px;
  display: flex;
  justify-content: flex-end;
}
.download-btn {
  background: linear-gradient(90deg, #236a3a 0%, #3bb54a 100%);
  color: #fff;
  font-size: 15px;
  font-weight: bold;
  border: none;
  border-radius: 12px;
  padding: 8px 20px;
  cursor: pointer;
  box-shadow: 0 2px 8px #236a3a11;
  display: flex;
  align-items: center;
  gap: 6px;
  transition: background 0.2s, transform 0.15s;
}
.download-btn:hover {
  background: linear-gradient(90deg, #1e5631 0%, #2ecc71 100%);
  transform: translateY(-1px) scale(1.02);
}
.download-icon {
  font-size: 16px;
}
.empty-state {
  color: #bbb;
  font-size: 17px;
  margin-top: 60px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  min-height: 200px;
}
.empty-illustration {
  margin-bottom: 20px;
  opacity: 0.7;
  transform: scale(1.2);
}
.empty-title { font-size: 20px; color:#666; font-weight: 800; }
.empty-hints { margin-top: 10px; display:flex; gap:8px; flex-wrap:wrap; justify-content:center; }
.hint-chip { padding:6px 10px; border-radius: 999px; background:#f3f4f6; color:#666; font-size:12px; border:1px solid #e5e7eb; }
.fade-enter-active, .fade-leave-active {
  transition: opacity 0.3s;
}
.fade-enter-from, .fade-leave-to {
  opacity: 0;
}
.sidebar-wrapper.disabled {
  pointer-events: none;
  opacity: 0.6;
}
</style>

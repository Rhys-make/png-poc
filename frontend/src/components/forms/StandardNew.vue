<script setup>
import Sidebar from '../common/Sidebar.vue'
import Loading from '../common/Loading.vue'
import { ref, defineProps, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { useRouter } from 'vue-router'
import { API_BASE_URL, API_ENDPOINTS, authenticatedFetch } from '../../config/api.js'
const router = useRouter()

const route = useRoute()
const item = ref(null)
const documentDetail = ref(null)

const props = defineProps({ item: Object })
const emit = defineEmits(['change-view'])
function handleSidebarChange(view) {
  emit('change-view', view)
}

// 新增tab相关数据
const activeTab = ref('Overview')
const overviewInfo = ref({
  timeline: 0,
  comments: 0
})

// Tab切换函数
function switchTab(tabName, event) {
  console.log('=== Tab切换调试信息 ===')
  console.log('点击的标签页:', tabName)
  console.log('切换前的活动标签页:', activeTab.value)
  console.log('事件对象:', event)
  
  try {
    activeTab.value = tabName
    console.log('切换后的活动标签页:', activeTab.value)
    console.log('activeTab的响应式状态:', activeTab)
    console.log('=== Tab切换完成 ===')
  } catch (error) {
    console.error('Tab切换时出错:', error)
  }
}

// ====== 平均评论数相关 ======
const isAboveAverage = ref(false)

async function fetchCommentComparison() {
  const documentId = route.query.id;
  if (!documentId) return;
  try {
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.COMMENT_COMPARISON}/${documentId}/comment-comparison`, {
      method: 'GET'
    });
    const data = await response.json();
    if (data.code === 200 && data.data) {
      isAboveAverage.value = data.data.comparison_result === 1;
    } else {
      isAboveAverage.value = false;
    }
  } catch (e) {
    isAboveAverage.value = false;
  }
}

// 页面加载和文档ID变化时调用
watch(() => route.query.id, fetchCommentComparison)

// 计算从上传时间到现在的时间差（天数）
function calculateTimeline(uploadTime) {
  if (!uploadTime) return 0;
  
  try {
    const uploadDate = new Date(uploadTime);
    const currentDate = new Date();
    const timeDiff = currentDate.getTime() - uploadDate.getTime();
    const daysDiff = Math.floor(timeDiff / (1000 * 3600 * 24));
    
    // 处理负数情况（未来日期）
    if (daysDiff < 0) {
      return Math.abs(daysDiff); // 返回绝对值，表示还有多少天
    }
    
    return daysDiff;
  } catch (error) {
    console.error('计算时间差时出错:', error);
    return 0;
  }
}

// 判断是否为未来日期
function isFutureDate(uploadTime) {
  if (!uploadTime) return false;
  
  try {
    const uploadDate = new Date(uploadTime);
    const currentDate = new Date();
    return uploadDate.getTime() > currentDate.getTime();
  } catch (error) {
    return false;
  }
}

// 获取Timeline描述文本
function getTimelineDescription() {
  if (historyList.value.length === 0) return 'since document upload';
  
  const latestUpload = historyList.value[0];
  if (!latestUpload || !latestUpload.upload_time) {
    return 'since document upload';
  }
  
  if (isFutureDate(latestUpload.upload_time)) {
    return 'until document upload';
  } else {
    return 'since document upload';
  }
}

// 计算Review Deadline（上传时间+6个月）
function calculateReviewDeadline() {
  if (!documentDetail.value?.upload_time) {
    return 'N/A';
  }
  
  try {
    const uploadDate = new Date(documentDetail.value.upload_time);
    const deadlineDate = new Date(uploadDate);
    deadlineDate.setMonth(deadlineDate.getMonth() + 6);
    
    // 格式化日期为 YYYY-MM-DD
    const year = deadlineDate.getFullYear();
    const month = String(deadlineDate.getMonth() + 1).padStart(2, '0');
    const day = String(deadlineDate.getDate()).padStart(2, '0');
    
    return `${year}-${month}-${day}`;
  } catch (error) {
    console.error('计算Review Deadline时出错:', error);
    return 'N/A';
  }
}

// 合并的Review按钮处理函数
async function handleReviewAction() {
  console.log('Review action button clicked');
  console.log('当前流程状态:', processStatus.value);
  
  const documentId = route.query.id;
  if (!documentId) {
    console.error('文档ID未找到');
    alert('文档ID未找到');
    return;
  }
  
  console.log('文档ID:', documentId);
  
  // 检查当前Review阶段的状态
  const reviewStage = processStatus.value?.stages?.find(s => s.id === 'review');
  const isReviewInProgress = reviewStage?.status === 1;
  
  console.log('Review阶段状态:', reviewStage);
  console.log('Review是否进行中:', isReviewInProgress);
  
  if (isReviewInProgress) {
    // 如果Review正在进行中，则完成Review
    if (confirm('Are you sure you want to complete the Review phase? This will advance to the Public Comment phase.')) {
      try {
        console.log('开始完成Review阶段...');
        const formData = new FormData();
        formData.append('stagename', 'public_comment');
        formData.append('status', '1'); // 1表示进行中
        
        const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.PROCESS_STATUS}/${documentId}/process-status`, {
          method: 'PUT',
          body: formData
        });
        
        const data = await response.json();
        console.log('完成Review响应:', data);
        
        if (data.code === 200) {
          alert('The Review phase has been completed! Now entering the Public Comment phase.');
          await fetchProcessStatus();
        } else {
          alert('更新失败: ' + (data.message || '未知错误'));
        }
      } catch (error) {
        console.error('Finish Review操作失败:', error);
        alert('操作失败: ' + error.message);
      }
    }
  } else {
    // 如果Review未开始，则开始Review
    if (confirm('Are you sure you want to start the Review phase? This will update the process status.')) {
      try {
        console.log('开始Review阶段...');
        const formData = new FormData();
        formData.append('stagename', 'review');
        formData.append('status', '1'); // 1表示进行中
        
        const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.PROCESS_STATUS}/${documentId}/process-status`, {
          method: 'PUT',
          body: formData
        });
        
        const data = await response.json();
        console.log('开始Review响应:', data);
        
        if (data.code === 200) {
          alert('The Review phase has started! The process status has been updated.');
          await fetchProcessStatus();
        } else {
          alert('更新失败: ' + (data.message || '未知错误'));
        }
      } catch (error) {
        console.error('Review操作失败:', error);
        alert('操作失败: ' + error.message);
      }
    }
  }
}

// 获取Review按钮文本
function getReviewButtonText() {
  const reviewStage = processStatus.value?.stages?.find(s => s.id === 'review');
  const isReviewInProgress = reviewStage?.status === 1;
  return isReviewInProgress ? 'Finish Review' : 'Review';
}

// 获取Review按钮图标
function getReviewButtonIcon() {
  const reviewStage = processStatus.value?.stages?.find(s => s.id === 'review');
  const isReviewInProgress = reviewStage?.status === 1;
  return isReviewInProgress ? '✅' : '📋';
}

// 获取Review按钮CSS类
function getReviewButtonClass() {
  const reviewStage = processStatus.value?.stages?.find(s => s.id === 'review');
  const isReviewInProgress = reviewStage?.status === 1;
  return isReviewInProgress ? 'finish-review-btn' : '';
}





// Reject按钮处理函数
function handleReject() {
  console.log('Reject button clicked');
  
  if (confirm('Are you sure you want to reject this standard? This will take you to the Public Comments section for review.')) {
    // 直接跳转到Public Comments标签页
    activeTab.value = 'Public Comments';
    
    // 可选：显示一个简单的提示
    setTimeout(() => {
      alert('Please review and add comments in the Public Comments section.');
    }, 100);
  }
}

// Approve按钮处理函数
async function handleApprove() {
  console.log('Approve button clicked');
  
  const documentId = route.query.id;
  if (!documentId) {
    alert('文档ID未找到');
    return;
  }
  
  if (confirm('Are you sure you want to approve this standard? This will complete the Ballot & Approval phase and finalize the publication process.')) {
    try {
      // 调用后端接口更新流程状态
      
      const formData = new FormData();
      formData.append('stagename', 'final_publication');
      formData.append('status', '2'); // 2表示已完成
      
      const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.PROCESS_STATUS}/${documentId}/process-status`, {
        method: 'PUT',
        body: formData
      });
      
      const data = await response.json();
      
      if (data.code === 200) {
        alert('The standard has been approved! The Ballot & Approval phase is completed and the publication process is finalized.');
        // 重新获取流程状态以更新界面
        await fetchProcessStatus();
      } else {
        alert('更新失败: ' + (data.message || '未知错误'));
      }
    } catch (error) {
      console.error('Approve操作失败:', error);
      alert('操作失败: ' + error.message);
    }
  }
}

// 下载文件函数
async function downloadFile(fileId, filename) {
  try {
    // 使用authenticatedFetch获取文件blob
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.HISTORY_DOWNLOAD}/${fileId}`, {
      method: 'GET',
      skipJsonParse: true // 跳过JSON解析，直接返回response
    });
    
    if (!response.ok) {
      throw new Error(`HTTP error! status: ${response.status}`);
    }
    
    // 获取文件blob
    const blob = await response.blob();
    
    // 创建下载链接
    const url = window.URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = filename || 'document';
    link.style.display = 'none';
    
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    
    // 清理URL对象
    window.URL.revokeObjectURL(url);
    
  } catch (error) {
    console.error('Download failed:', error);
    alert('Download failed: ' + error.message);
  }
}

// 评论相关逻辑
const comments = ref([])
const newComment = ref('')
const submitting = ref(false)
const loadingComments = ref(false)
const commentsError = ref('')

async function fetchComments() {
  const documentId = route.query.id;
  if (!documentId) return;
  loadingComments.value = true;
  commentsError.value = '';
  try {
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.COMMENTS}/${documentId}`, {
      method: 'GET'
    });
    const data = await response.json();
    console.log('当前文档id:', documentId)
    console.log('评论接口返回', data)
    if (data.code === 200) {
      comments.value = data.data || [];
      // 更新Public Comments数量
      overviewInfo.value.comments = comments.value.length;
    } else {
      commentsError.value = data.message || 'Failed to obtain the comments';
    }
  } catch (e) {
    commentsError.value = 'Network error, Failed to obtain the comments';
  } finally {
    loadingComments.value = false;
  }
}

const historyList = ref([])
const loadingHistory = ref(false)
const historyError = ref('')

async function fetchHistory() {
  const id = route.query.id
  if (!id) return
  loadingHistory.value = true
  historyError.value = ''
  try {

    
    const res = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.HISTORY}/${id}`, {
      method: 'GET'
    })
    const data = await res.json()
    console.log('History API response:', data) // 添加调试日志
    if (data.code === 200) {
      // 后端返回的data.data是get_history_async的结果，其中包含code和data字段
      const historyData = data.data
      if (historyData && historyData.code === 200) {
        historyList.value = historyData.data || []
      } else {
        historyList.value = []
      }
      
      // 计算Timeline：使用最新的上传时间
      console.log('History list loaded:', historyList.value) // 添加调试日志
      if (historyList.value.length > 0) {
        const latestUpload = historyList.value[0]; // 假设按时间倒序排列
        if (latestUpload && latestUpload.upload_time) {
          const timelineDays = calculateTimeline(latestUpload.upload_time);
          overviewInfo.value.timeline = timelineDays;
        }
      }
    } else {
      historyError.value = data.message || 'Failed to fetch history.'
    }
  } catch (e) {
    historyError.value = 'Network error, failed to fetch history.'
  } finally {
    loadingHistory.value = false
  }
}

// 流程状态相关数据
const processStatus = ref(null)
const loadingProcessStatus = ref(false)
const processStatusError = ref('')

async function fetchProcessStatus() {
  const documentId = route.query.id;
  if (!documentId) {
    console.log('fetchProcessStatus: 文档ID为空');
    return;
  }
  
  console.log('fetchProcessStatus: 开始获取流程状态，文档ID:', documentId);
  loadingProcessStatus.value = true;
  processStatusError.value = '';
  
  try {
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.PROCESS_STATUS}/${documentId}/process-status`, {
      method: 'GET'
    });
    const data = await response.json();
    console.log('fetchProcessStatus: API响应:', data);
    
    if (data.code === 200) {
      processStatus.value = data.data;
      console.log('fetchProcessStatus: 流程状态已更新:', processStatus.value);
    } else {
      processStatusError.value = data.message || '获取流程状态失败';
      console.error('fetchProcessStatus: API错误:', data.message);
    }
  } catch (e) {
    processStatusError.value = 'Network error. Failed to obtain the process status.';
    console.error('fetchProcessStatus: 网络错误:', e);
  } finally {
    loadingProcessStatus.value = false;
    console.log('fetchProcessStatus: 加载完成');
  }
}

// 获取阶段状态类名
function getStageStatusClass(stage) {
  if (stage.status === 2) return 'completed';
  if (stage.status === 1) return 'in-progress';
  return 'pending';
}

// 获取阶段图标
function getStageIcon(stage) {
  if (stage.status === 2) return '✓'; // 使用更优雅的勾选符号
  if (stage.status === 1) return '⟳'; // 使用旋转符号表示进行中
  return '○'; // 使用空心圆表示未开始
}

// 获取阶段图标类名
function getStageIconClass(stage) {
  if (stage.status === 2) return 'success';
  if (stage.status === 1) return 'progress';
  return 'pending';
}

// 统一的初始化函数
async function initializeComponent() {
  const id = route.query.id
  if (!id) return
  
  try {
    // 从 localStorage 读取文档列表
    const allDocs = JSON.parse(localStorage.getItem('allDocs') || '[]')
    item.value = allDocs.find(doc => String(doc.id) === String(id))
    
    // 并发获取所有数据
    await Promise.all([
      fetchCommentComparison(),
      fetchComments(),
      fetchHistory(),
      fetchProcessStatus(),
      fetchDocumentDetail()
    ])
  } catch (error) {
    console.error('初始化组件时出错:', error)
  }
}

// 获取文档详情的函数
async function fetchDocumentDetail() {
  const id = route.query.id
  if (!id) return
  
  try {
    const res = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.SELECT_DOCUMENTS}`, {
      method: 'GET'
    })
    const data = await res.json()
    if (data.code === 200 && Array.isArray(data.data)) {
      documentDetail.value = data.data.find(doc => String(doc.id) === String(id))
    }
  } catch (e) {
    console.error('获取文档详情失败:', e)
  }
}

// 统一的监听器函数
async function handleRouteChange(newId) {
  if (!newId) return
  
  try {
    // 从 localStorage 读取文档列表
    const allDocs = JSON.parse(localStorage.getItem('allDocs') || '[]')
    item.value = allDocs.find(doc => String(doc.id) === String(newId))
    
    // 并发获取所有数据
    await Promise.all([
      fetchCommentComparison(),
      fetchComments(),
      fetchHistory(),
      fetchProcessStatus(),
      fetchDocumentDetail()
    ])
  } catch (error) {
    console.error('路由变化时出错:', error)
  }
}

// 单个 onMounted 钩子
onMounted(initializeComponent)

// 监听路由变化
watch(() => route.query.id, handleRouteChange)

async function submitComment() {
  if (!newComment.value.trim()) return;
  const documentId = route.query.id;
  if (!documentId) {
    alert('未获取到文档ID');
    return;
  }

  submitting.value = true;
  try {
    const formData = new FormData();
    formData.append('comment', newComment.value.trim());
          const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.COMMENT}/${documentId}`, {
      method: 'POST',
      body: formData
    });
    const data = await response.json();
    if (data.code === 200) {
      alert('Comment submitted successfully!');
      newComment.value = '';
      // 提交成功后刷新评论列表
      await fetchComments();
      
      // 在成功提交评论后，自动推进流程状态
      try {
        const formData = new FormData();
        formData.append('stagename', 'ballot_approval');
        formData.append('status', '1'); // 1表示进行中
        
        const statusResponse = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.PROCESS_STATUS}/${documentId}/process-status`, {
          method: 'PUT',
          body: formData
        });
        
        const statusData = await statusResponse.json();
        
        if (statusData.code === 200) {
          // 静默更新流程状态，不显示额外提示
          await fetchProcessStatus();
        }
      } catch (statusError) {
        console.error('流程状态更新失败:', statusError);
        // 静默处理错误，不影响评论提交的成功体验
      }
    } else {
      if (data.message === 'The token has expired. Please log in again.') {
        alert('The token has expired. Please log in again.');
      } else {
        alert(data.message || 'Submission failed.');
      }
    }
  } catch (e) {
    alert('Network error.');
  } finally {
    submitting.value = false;
  }
}

const suggestionDialog = ref(false)
const suggestionContent = ref('')
const suggestionLoading = ref(false)
const suggestionError = ref('')
const suggestionList = ref([]);

async function showSuggestion(commentId) {
  suggestionDialog.value = true;
  suggestionContent.value = '';
  suggestionError.value = '';
  suggestionLoading.value = true;
  suggestionList.value = [];
  try {
    
    const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.COMMENT_SUGGESTION}/${commentId}`, {
      method: 'GET'
    });
    const data = await response.json();
    if (data.code === 200) {
      // 尝试解析为对象数组
      let arr = [];
      try {
        arr = typeof data.data === 'string' ? JSON.parse(data.data) : data.data;
      } catch {
        arr = [];
      }
      if (Array.isArray(arr)) {
        suggestionList.value = arr;
      } else {
        suggestionContent.value = typeof data.data === 'string' ? data.data : JSON.stringify(data.data, null, 2);
      }
    } else {
      suggestionError.value = data.message || 'Failed to obtain AI suggestions';
    }
  } catch (e) {
    suggestionError.value = 'Network error. Failed to obtain AI suggestions.';
  } finally {
    suggestionLoading.value = false;
  }
}
function closeSuggestionDialog() {
  suggestionDialog.value = false;
}

// 比对相关方法
function splitContent(content) {
  if (!content) return [];
  return content.split('\n').filter(line => line.trim() !== '');
}

function getRemovals(item) {
  if (!item.original || !item.modified) return [];
  const originalLines = splitContent(item.original);
  const modifiedLines = splitContent(item.modified);
  return originalLines.filter(line => !modifiedLines.includes(line));
}

function getAdditions(item) {
  if (!item.original || !item.modified) return [];
  const originalLines = splitContent(item.original);
  const modifiedLines = splitContent(item.modified);
  return modifiedLines.filter(line => !originalLines.includes(line));
}

function getUnchanged(item) {
  if (!item.original || !item.modified) return [];
  const originalLines = splitContent(item.original);
  const modifiedLines = splitContent(item.modified);
  return originalLines.filter(line => modifiedLines.includes(line));
}

function getAllOriginalLines(item) {
  if (!item.original) return [];
  return splitContent(item.original);
}

function getAllModifiedLines(item) {
  if (!item.modified) return [];
  return splitContent(item.modified);
}

function getOriginalWithContext(item) {
  if (!item.original) return [];
  const originalLines = splitContent(item.original);
  const modifiedLines = splitContent(item.modified);
  
  // 显示所有原文行，包括那些在修改版本中不存在的
  return originalLines.map((line, index) => ({
    line,
    index: index + 1,
    isRemoved: !modifiedLines.includes(line),
    isUnchanged: modifiedLines.includes(line),
    status: !modifiedLines.includes(line) ? 'removed' : 'unchanged'
  }));
}

function getModifiedWithContext(item) {
  if (!item.modified) return [];
  const originalLines = splitContent(item.original);
  const modifiedLines = splitContent(item.modified);
  
  // 显示所有修改后的行，包括新增的
  return modifiedLines.map((line, index) => ({
    line,
    index: index + 1,
    isAdded: !originalLines.includes(line),
    isUnchanged: originalLines.includes(line)
  }));
}

function isRemoved(line, item) {
  return getRemovals(item).includes(line);
}

function isAdded(line, item) {
  return getAdditions(item).includes(line);
}

function isUnchanged(line, item) {
  return getUnchanged(item).includes(line);
}
</script>

<template>
  <div class="layout-container">
    <Sidebar @change-view="handleSidebarChange" />
    <div class="main-area">
      <div class="card-layout">
        <div class="info-card">
          <div class="info-header">
            <div class="info-title">
              <span class="title-icon">📄</span>
              Standard Information
            </div>
            <div class="info-desc">Document details and metadata</div>
          </div>
          
          <div class="info-content">
            <div class="info-item">
              <div class="info-label">
                <span class="label-icon">📝</span>
                <span>Document Name</span>
              </div>
              <div class="info-value filename">{{ documentDetail?.filename || '-' }}</div>
            </div>
            
            <div class="info-item">
              <div class="info-label">
                <span class="label-icon">🏷️</span>
                <span>Category</span>
              </div>
              <div class="info-value category">{{ documentDetail?.classification || '-' }}</div>
            </div>
            
            <div class="info-item">
              <div class="info-label">
                <span class="label-icon">👤</span>
                <span>Uploader</span>
              </div>
              <div class="info-value">{{ documentDetail?.username || '-' }}</div>
            </div>
            
            <div class="info-item">
              <div class="info-label">
                <span class="label-icon">🕒</span>
                <span>Upload Time</span>
              </div>
              <div class="info-value time">{{ documentDetail?.upload_time || '-' }}</div>
            </div>
            
            <div class="info-item">
              <div class="info-label">
                <span class="label-icon">🔒</span>
                <span>Access Level</span>
              </div>
              <div class="info-value">
                <span :class="['access-badge', documentDetail?.access === 'Paid' ? 'access-paid' : 'access-free']">
                  {{ documentDetail?.access || '-' }}
                </span>
              </div>
            </div>
          </div>
        </div>
        <div class="stage-card">
          <div v-if="loadingProcessStatus" class="stage-loading">
            <div class="loading-spinner"></div>
            <span>加载流程状态中...</span>
          </div>
          
          <div v-else-if="processStatusError" class="stage-error">
            <div class="error-icon">⚠️</div>
            <span>{{ processStatusError }}</span>
          </div>
          
          <div v-else-if="processStatus" class="stage-content">
            <div class="stage-title">Current Stage: {{ processStatus.current_stage }}</div>
            <div class="stage-desc">{{ processStatus.process_name }}</div>
            <div class="stage-list">
              <!-- 固定的 Draft Proposal Submission 阶段 -->
              <div class="stage-item completed">
                <span class="circle success">✓</span>
                <span class="stage-text main">Draft Proposal Submission</span>
                <span class="stage-status">Completed</span>
              </div>
              
              <!-- 其他动态阶段 -->
              <div 
                v-for="stage in processStatus.stages.filter(s => s.id !== 'draft_proposal')" 
                :key="stage.id"
                :class="['stage-item', getStageStatusClass(stage)]"
              >
                <span :class="['circle', getStageIconClass(stage)]">{{ getStageIcon(stage) }}</span>
                <span class="stage-text main">{{ stage.name }}</span>
                <span class="stage-status">{{ stage.status_name }}</span>
              </div>
            </div>
          </div>
          
          <div v-else class="stage-content">
            <div class="stage-title">Current Stage: Draft Proposal Submission</div>
            <div class="stage-desc">Standards Adoption Process (≤6 months)</div>
            <div class="stage-list">
              <!-- 固定的 Draft Proposal Submission 阶段 -->
              <div class="stage-item completed">
                <span class="circle success">✓</span>
                <span class="stage-text main">Draft Proposal Submission</span>
                <span class="stage-status">Completed</span>
              </div>
              
              <!-- 默认的其他阶段 -->
              <div class="stage-item pending">
                <span class="circle pending">○</span>
                <span class="stage-text main">Review</span>
                <span class="stage-status">Not Started</span>
              </div>
              <div class="stage-item pending">
                <span class="circle pending">○</span>
                <span class="stage-text main">Public Comment</span>
                <span class="stage-status">Not Started</span>
              </div>
              <div class="stage-item pending">
                <span class="circle pending">○</span>
                <span class="stage-text main">Ballot & Approval</span>
                <span class="stage-status">Not Started</span>
              </div>
              <div class="stage-item pending">
                <span class="circle pending">○</span>
                <span class="stage-text main">Final Publication</span>
                <span class="stage-status">Not Started</span>
              </div>
            </div>
          </div>
        </div>
      </div>
      <!-- 新增Tab卡片区域 -->
      <div class="tab-card">
        <div class="tab-nav">
          <button class="tab-btn" :class="{active: activeTab==='Overview'}" @click="switchTab('Overview', $event)" @mousedown="console.log('Overview按钮被按下')" @mouseup="console.log('Overview按钮被释放')">Overview</button>
          <button class="tab-btn" :class="{active: activeTab==='Documents'}" @click="switchTab('Documents', $event)" @mousedown="console.log('Documents按钮被按下')" @mouseup="console.log('Documents按钮被释放')">Documents</button>
          <button class="tab-btn" :class="{active: activeTab==='Public Comments'}" @click="switchTab('Public Comments', $event)" @mousedown="console.log('Public Comments按钮被按下')" @mouseup="console.log('Public Comments按钮被释放')">Public Comments</button>
          <button class="tab-btn" :class="{active: activeTab==='Approval Process'}" @click="switchTab('Approval Process', $event)" @mousedown="console.log('Approval Process按钮被按下')" @mouseup="console.log('Approval Process按钮被释放')">Approval Process</button>
          <button class="tab-btn" :class="{active: activeTab==='History'}" @click="switchTab('History', $event)" @mousedown="console.log('History按钮被按下')" @mouseup="console.log('History按钮被释放')">History</button>
        </div>
        <div v-if="activeTab==='Overview'" class="overview-box">
          <div class="overview-title">Standard Overview</div>
          <div class="overview-desc">Key information and status of the standard</div>
          <div class="overview-cards">
            <div class="overview-card">
              <div class="card-icon">🕒 Timeline</div>
              <div class="card-main">{{ overviewInfo.timeline }} days</div>
              <div class="card-desc">{{ getTimelineDescription() }}</div>
            </div>
            <div class="overview-card">
              <div class="card-icon">📝 Public Comments</div>
              <div class="card-main">{{ overviewInfo.comments }}</div>
              <div class="card-desc">comments received</div>
            </div>
          </div>
          <div class="overview-actions">
            <button 
              :class="['review-btn', getReviewButtonClass()]" 
              @click="handleReviewAction"
            >
              <span class="btn-icon">{{ getReviewButtonIcon() }}</span>
              {{ getReviewButtonText() }}
            </button>
          </div>
        </div>
        <div v-if="activeTab==='Documents'" class="documents-box">
          <div class="document-history-header">
            <div class="history-icon">📄</div>
            <div class="history-title">Document History</div>
            <div class="history-desc">Track all document versions and uploads</div>
          </div>
          
          <div class="placeholder-box">
            <div class="placeholder-text">This feature is under development.</div>
          </div>
        </div>
        <div v-if="activeTab==='Public Comments'" class="public-comments-tab-card">
          <div class="public-comments-box public-comments-centered">
        <div class="public-comments-title">Public Comments</div>
        <div class="public-comments-desc">Feedback received during the public consultation period</div>
        <div v-if="loadingComments" style="color:#888; font-size:16px; margin-bottom:12px;">Loading comments...</div>
        <div v-if="commentsError" class="ai-error-tip ai-error-fail" style="margin-bottom:12px;">{{ commentsError }}</div>
        <div class="comment-list">
              <div class="comment-item" v-for="(c, idx) in comments" :key="c.id || idx" style="background:#fdf3e6; border-radius:8px; padding:16px 18px 10px 18px; border:1px solid #f5e2c8; margin-bottom:16px; position:relative;">
                <div class="comment-date" style="font-size:14px; color:#a68c4a; font-weight:bold; margin-bottom:4px;">{{ c.created_date || c.date }}</div>
                <div class="comment-content" style="font-size:15px; color:#444; padding-left:2px;">{{ c.comment || c.content }}</div>
                <button class="ai-suggestion-btn" @click="showSuggestion(c.id)">Suggestion</button>
              </div>
            </div>
            <hr style="margin:24px 0 18px 0; border: none; border-top: 1.5px solid #eceae6;" />
            <div class="add-comment-label" style="font-size:16px; color:#7a715a; margin-bottom:8px; font-weight:500;">Add Your Comment</div>
            <textarea class="comment-input" v-model="newComment" placeholder="Type your comment here..." style="width:100%; min-height:54px; border:1.5px solid #eceae6; border-radius:8px; padding:12px 14px; font-size:15px; margin-bottom:18px; resize:vertical; background:#f8f8f7; color:#3a2f1a;"></textarea>
            <div class="comment-btn-row" style="display:flex; justify-content:flex-end; margin-top:0; align-items:center;">
              <button class="submit-comment-btn" :disabled="submitting" @click="submitComment"
                :style="submitting ? 'background:#bdbdbd; color:#fff; cursor:not-allowed; opacity:0.7; font-size:20px; padding:16px 44px; border-radius:12px;' : 'background:#236a3a; color:#fff; cursor:pointer; font-size:17px; padding:12px 32px; border-radius:8px;'"
              >
                <span class="btn-icon">✎</span> Submit Comment
              </button>

              <div v-if="submitting" class="submitting-loading">
                <div class="loading-spinner-small"></div>
                <span class="loading-text">Submitting, please wait...</span>
              </div>
            </div>
          </div>
        </div>
        <div v-if="activeTab==='Approval Process'" class="approval-process-box">
          <div class="approval-title">Approval Process</div>
          <div class="approval-desc">Review and make decision on this standard</div>
          <div class="approval-content">
            <div class="approval-info">
              <div class="info-item">
                <span class="label">Standard Name:</span>
                <span class="value">{{ documentDetail?.filename || 'N/A' }}</span>
              </div>
              <div class="info-item">
                <span class="label">User Name:</span>
                <span class="value">{{ documentDetail?.username || 'N/A' }}</span>
              </div>
              <div class="info-item">
                <span class="label">Review Deadline:</span>
                <span class="value">{{ calculateReviewDeadline() }}</span>
              </div>
            </div>
            <div class="approval-actions">
              <button class="reject-btn" @click="handleReject">
                <span class="btn-icon">❌</span>
                Reject
              </button>
              <button class="approve-btn" @click="handleApprove">
                <span class="btn-icon">✅</span>
                Approve
              </button>
            </div>
          </div>
        </div>
        <div v-if="activeTab==='History'" class="history-tab-box">
          <div class="history-tab-header">
            <div class="history-tab-icon">📋</div>
            <div class="history-tab-title">Document History</div>
            <div class="history-tab-desc">Track all document versions and uploads</div>
          </div>
          
          <div v-if="loadingHistory" class="history-loading">
            <div class="loading-spinner"></div>
            <span>Loading history...</span>
          </div>
          
          <div v-if="historyError" class="history-error">
            <div class="error-icon">⚠️</div>
            <span>{{ historyError }}</span>
          </div>
          
          <div v-if="historyList.length" class="history-content">
            <div class="history-cards">
              <div v-for="h in historyList" :key="h.id" class="history-card">
                <div class="history-card-header">
                  <div class="file-icon">📄</div>
                  <div class="file-info">
                    <div class="filename">{{ h.filename }}</div>
                    <div class="upload-time">{{ h.upload_time }}</div>
                  </div>
                  <div class="access-badge" :class="h.access === 'Paid' ? 'access-paid' : 'access-free'">
                    {{ h.access }}
                  </div>
                </div>
                <div class="history-card-body">
                  <div class="uploader-info">
                    <span class="label">Uploader:</span>
                    <span class="value">{{ h.username }}</span>
                  </div>
                  <div class="card-actions">
                    <button @click="downloadFile(h.id, h.filename)" class="download-btn">
                      <span class="btn-icon">⬇️</span>
                      Download
                    </button>
                  </div>
                </div>
              </div>
            </div>
          </div>
          
          <div v-else-if="!loadingHistory && !historyError" class="history-empty">
            <div class="empty-icon">📋</div>
            <div class="empty-title">No History Found</div>
            <div class="empty-desc">No document history available for this standard.</div>
          </div>
        </div>
      </div>
      <!-- 新增Public Comments卡片区块 -->
      <div class="ai-insights-box">
        <div class="ai-insights-title">AI-Assisted Insights</div>
        <div class="ai-insights-desc">The AI has analyzed this certificate and identified the following issues</div>
        <div class="ai-insight-list">
          <div v-if="isAboveAverage" class="ai-insight-card orange-card">
            <div class="ai-icon">📈</div>
            <div class="ai-insight-content">
              <div class="ai-insight-title-card">High Public Engagement</div>
              <div class="ai-insight-desc-card">This standard has received above-average public comments.</div>
            </div>
          </div>
          <div v-else class="ai-insight-card green-card">
            <div class="ai-icon">📊</div>
            <div class="ai-insight-content">
              <div class="ai-insight-title-card">Average Public Engagement</div>
              <div class="ai-insight-desc-card">This standard has received average public comments.</div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  <div v-if="suggestionDialog" class="modal-overlay">
    <div class="modal-dialog">
      <div class="modal-header">
        <span class="modal-title">Historical AI suggestions</span>
        <span class="modal-close" @click="closeSuggestionDialog">×</span>
      </div>
      <div class="modal-body">
        <div v-if="suggestionLoading" class="modal-loading-container">
          <Loading 
            type="spinner" 
            container="container" 
            size="large" 
            text="Loading AI suggestions, please wait..."
          />
        </div>
        <div v-else-if="suggestionError" class="ai-error-tip ai-error-fail">{{ suggestionError }}</div>
        <template v-else-if="suggestionList.length">
          <div v-for="(item, idx) in suggestionList" :key="idx" class="comparison-container">
            <div class="comparison-header">
              <div class="comparison-title">AI Suggestion Comparison</div>
            </div>
            <div class="comparison-content">
              <div class="comparison-panel">
                <div class="panel-header">
                  <span class="panel-label">Original</span>
                  <span class="removal-count" v-if="getRemovals(item).length">{{ getRemovals(item).length }} removals</span>
                  <span class="unchanged-count" v-if="getUnchanged(item).length">{{ getUnchanged(item).length }} unchanged</span>
                  <span class="total-count">{{ getOriginalWithContext(item).length }} total lines</span>
                </div>
                <div class="panel-content original-content">
                  <div v-for="lineData in getOriginalWithContext(item)" :key="lineData.index" 
                       class="content-line"
                       :class="{ 
                         'removed': lineData.isRemoved,
                         'unchanged': lineData.isUnchanged
                       }">
                    <span class="line-number">{{ lineData.index }}</span>
                    <span class="line-text">{{ lineData.line }}</span>
                    <span v-if="lineData.isRemoved" class="line-status">❌</span>
                    <span v-else-if="lineData.isUnchanged" class="line-status">✓</span>
                  </div>
                  <!-- 显示原文中所有行，包括被删除的 -->
                  <div v-if="getRemovals(item).length > 0" class="context-separator">
                    <span class="separator-text">Deleted content (not in modified version)</span>
                  </div>
                </div>
              </div>
              <div class="comparison-panel">
                <div class="panel-header">
                  <span class="panel-label">Modified</span>
                  <span class="addition-count" v-if="getAdditions(item).length">{{ getAdditions(item).length }} additions</span>
                  <span class="unchanged-count" v-if="getUnchanged(item).length">{{ getUnchanged(item).length }} unchanged</span>
                  <span class="total-count">{{ getModifiedWithContext(item).length }} total lines</span>
                </div>
                <div class="panel-content modified-content">
                  <div v-for="lineData in getModifiedWithContext(item)" :key="lineData.index" 
                       class="content-line"
                       :class="{ 
                         'added': lineData.isAdded,
                         'unchanged': lineData.isUnchanged
                       }">
                    <span class="line-number">{{ lineData.index }}</span>
                    <span class="line-text">{{ lineData.line }}</span>
                    <span v-if="lineData.isAdded" class="line-status">➕</span>
                    <span v-else-if="lineData.isUnchanged" class="line-status">✓</span>
                  </div>
                  <!-- 显示修改版本中新增的内容 -->
                  <div v-if="getAdditions(item).length > 0" class="context-separator">
                    <span class="separator-text">Added content (not in original)</span>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </template>
        <pre v-else class="ai-suggestion-content-pre">{{ suggestionContent }}</pre>
      </div>
      <div class="modal-footer">
      </div>
    </div>
  </div>
</template>

<style scoped>
.layout-container {
  display: flex;
  min-height: 100vh;
  background: #f5f5f5;
}
.main-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  padding: 0 0 0 0;
}
.breadcrumb {
  color: #888;
  font-size: 15px;
  margin: 32px 0 0 32px;
}
.breadcrumb span {
  margin: 0 4px;
}
.main-title-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  margin: 18px 32px 0 32px;
}
.main-title {
  font-size: 24px;
  font-weight: bold;
  color: #222;
}
.main-subtitle {
  font-size: 15px;
  color: #666;
  margin-left: 16px;
  flex: 1;
}
.main-logo {
  font-size: 15px;
  color: #0077c8;
  font-weight: bold;
  margin-left: 16px;
  display: flex;
  align-items: center;
}
.card-layout {
  display: flex;
  gap: 32px;
  margin: 32px 32px 0 32px;
}
.info-card, .stage-card {
  background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
  border-radius: 16px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  padding: 32px 28px;
  min-width: 320px;
  flex: 1;
  border: 1px solid rgba(226, 232, 240, 0.8);
  transition: all 0.3s ease;
}

.stage-card {
  background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%);
  border: 1px solid rgba(59, 130, 246, 0.1);
  position: relative;
  overflow: hidden;
}

.stage-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 4px;
  background: linear-gradient(90deg, #10b981, #f59e0b, #3b82f6);
  border-radius: 16px 16px 0 0;
}
.info-header {
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid rgba(226, 232, 240, 0.6);
}

.info-title {
  font-size: 20px;
  font-weight: 700;
  color: #1f2937;
  margin-bottom: 8px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.title-icon {
  font-size: 24px;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.1));
}

.info-desc {
  font-size: 14px;
  color: #6b7280;
  line-height: 1.4;
}

.info-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-item {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 16px;
  background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
  border-radius: 12px;
  border: 1px solid rgba(226, 232, 240, 0.6);
  transition: all 0.3s ease;
  animation: slideInRight 0.6s ease forwards;
}

.info-item:nth-child(1) { animation-delay: 0.1s; }
.info-item:nth-child(2) { animation-delay: 0.2s; }
.info-item:nth-child(3) { animation-delay: 0.3s; }
.info-item:nth-child(4) { animation-delay: 0.4s; }
.info-item:nth-child(5) { animation-delay: 0.5s; }

.info-item:hover {
  transform: translateY(-2px);
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
  border-color: rgba(59, 130, 246, 0.2);
}

.info-label {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  color: #374151;
  min-width: 120px;
}

.label-icon {
  font-size: 16px;
  opacity: 0.8;
}

.info-value {
  text-align: right;
  color: #1f2937;
  font-weight: 500;
  max-width: 60%;
  word-break: break-word;
}

.info-value.filename {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 13px;
  color: #059669;
  background: rgba(5, 150, 105, 0.1);
  padding: 4px 8px;
  border-radius: 6px;
  border: 1px solid rgba(5, 150, 105, 0.2);
}

.info-value.category {
  color: #7c3aed;
  font-weight: 600;
}

.info-value.time {
  color: #dc2626;
  font-weight: 600;
  font-size: 14px;
}
.access-badge {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  transition: all 0.3s ease;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.access-paid {
  background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%);
  color: #92400e;
  border: 1px solid rgba(245, 158, 11, 0.3);
}

.access-paid:hover {
  background: linear-gradient(135deg, #fde68a 0%, #f59e0b 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
}

.access-free {
  background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
  color: #065f46;
  border: 1px solid rgba(16, 185, 129, 0.3);
}

.access-free:hover {
  background: linear-gradient(135deg, #a7f3d0 0%, #10b981 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}
.stage-title {
  font-size: 18px;
  font-weight: 700;
  margin-bottom: 6px;
  color: #1f2937;
  display: flex;
  align-items: center;
  gap: 8px;
}

.stage-title::before {
  content: '📋';
  font-size: 20px;
}

.stage-desc {
  font-size: 14px;
  color: #6b7280;
  margin-bottom: 20px;
  line-height: 1.4;
}

.stage-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
  position: relative;
  padding: 16px 0;
}

.stage-list::before {
  content: '';
  position: absolute;
  left: 3.875%;
  transform: translateX(-3.875%);        /* 这里控制连接线的水平位置 */
  top: 40px;         /* 这里控制连接线的顶部位置 */
  bottom: 40px;      /* 这里控制25连接线的底部位置 */
  width: 3px;
  background: linear-gradient(180deg, #10b981 0%, #f59e0b 50%, #d1d5db 100%);
  border-radius: 2px;
  z-index: 1;
}
.stage-item {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 16px;
  position: relative;
  z-index: 2;
  padding: 8px 12px;
  border-radius: 8px;
  transition: all 0.3s ease;
  margin-bottom: 4px;
}

.stage-item:hover {
  background: rgba(35, 106, 58, 0.05);
  transform: translateX(4px);
}

.stage-item .circle {
  width: 32px;
  height: 32px;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 50%;
  margin-right: 8px;
  font-weight: bold;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.stage-item .circle.success {
  border: 2px solid #10b981;
  font-size: 18px;
  background: linear-gradient(135deg, #10b981, #059669);
  color: #fff;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.3);
}

.stage-item .circle.progress {
  border: 2px solid #f59e0b;
  font-size: 16px;
  background: linear-gradient(135deg, #f59e0b, #d97706);
  color: #fff;
  box-shadow: 0 4px 12px rgba(245, 158, 11, 0.3);
  animation: pulse 2s infinite;
}

.stage-item .circle.pending {
  border: 2px solid #d1d5db;
  background: linear-gradient(135deg, #f9fafb, #f3f4f6);
  color: #9ca3af;
  font-size: 14px;
  box-shadow: 0 2px 6px rgba(0, 0, 0, 0.05);
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

@keyframes slideInRight {
  from {
    opacity: 0;
    transform: translateX(30px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.stage-item {
  animation: fadeInUp 0.6s ease-out;
}

.stage-item:nth-child(1) { animation-delay: 0.1s; }
.stage-item:nth-child(2) { animation-delay: 0.2s; }
.stage-item:nth-child(3) { animation-delay: 0.3s; }
.stage-item:nth-child(4) { animation-delay: 0.4s; }
.stage-item:nth-child(5) { animation-delay: 0.5s; }
.stage-item.completed .stage-text.main {
  font-weight: 600;
  color: #059669;
  font-size: 16px;
  transition: color 0.3s ease;
}

.stage-item.in-progress .stage-text.main {
  font-weight: 600;
  color: #d97706;
  font-size: 16px;
  transition: color 0.3s ease;
}

.stage-item.pending .stage-text.main {
  font-weight: 500;
  color: #6b7280;
  font-size: 16px;
  transition: color 0.3s ease;
}

.stage-item .stage-status {
  margin-left: auto;
  font-size: 12px;
  color: #9ca3af;
  font-weight: 500;
  padding: 4px 8px;
  border-radius: 12px;
  background: rgba(156, 163, 175, 0.1);
  transition: all 0.3s ease;
}

.stage-item.completed .stage-status {
  background: rgba(16, 185, 129, 0.1);
  color: #059669;
}

.stage-item.in-progress .stage-status {
  background: rgba(245, 158, 11, 0.1);
  color: #d97706;
}

/* 流程状态加载和错误状态样式 */
.stage-loading, .stage-error, .stage-placeholder {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px 20px;
  color: #8b8068;
  font-size: 16px;
}

.stage-loading .loading-spinner {
  width: 30px;
  height: 30px;
  border: 3px solid #f3f3f3;
  border-top: 3px solid #236a3a;
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-bottom: 12px;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.stage-error {
  color: #c0392b;
}

.stage-error .error-icon {
  font-size: 24px;
  margin-bottom: 8px;
}

.stage-placeholder .placeholder-icon {
  font-size: 32px;
  margin-bottom: 8px;
  opacity: 0.6;
}

.stage-content {
  width: 100%;
}
.ai-insights-box {
  background: #fff;
  border-radius: 10px;
  box-shadow: 0 2px 8px #0001;
  margin: 40px 32px 0 32px;
  padding: 32px 28px 24px 28px;
}
.ai-insights-title {
  font-size: 20px;
  font-weight: bold;
  color: #a68c4a;
}
.ai-insights-desc {
  color: #888;
  font-size: 15px;
  margin-bottom: 18px;
}
.ai-insight-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.ai-insight-card {
  display: flex;
  align-items: flex-start;
  border-radius: 8px;
  padding: 16px 18px 10px 18px;
  border: 1.5px solid #e0e0e0;
  background: #f6fdf6;
  gap: 16px;
}
.ai-insight-card.success {
  border-color: #bde5c8;
  background: #eafbe9;
}
.ai-insight-card.warning {
  border-color: #f5e2c8;
  background: #fdf3e6;
}
.ai-icon {
  font-size: 22px;
  margin-top: 2px;
}
.ai-insight-content {
  flex: 1;
}
.ai-insight-title {
  font-size: 16px;
  font-weight: bold;
  color: #3a5c2c;
  margin-bottom: 2px;
}
.ai-insight-card.warning .ai-insight-title {
  color: #a68c4a;
}
.ai-insight-desc {
  font-size: 15px;
  color: #444;
}
/* 顶部tab导航栏样式 */
.tab-nav {
  display: flex;
  gap: 2px;
  margin: 0 0 18px 0;
  padding-left: 2px;
  justify-content: center;
}
.tab-btn {
  background: #f7f7f7;
  border: none;
  border-radius: 6px 6px 0 0;
  padding: 10px 32px;
  font-size: 16px;
  color: #444;
  font-weight: 500;
  cursor: pointer;
  outline: none;
  box-shadow: 0 1px 2px #0001;
  margin-bottom: -2px;
  border-bottom: 2px solid transparent;
  transition: background 0.2s, color 0.2s, border-bottom 0.2s;
}
.tab-btn.active {
  background: #fff;
  color: #222;
  font-weight: 700;
  border-bottom: 2px solid #e0e0e0;
  box-shadow: 0 2px 8px #0001;
}
/* 新增Tab卡片区域样式 */
.tab-card {
  background: none;
  margin-top: 24px;
}
.tab-nav {
  display: flex;
  gap: 2px;
  margin: 0 0 18px 0;
  padding-left: 2px;
  justify-content: center;
}
.tab-btn {
  background: #f7f7f7;
  border: none;
  border-radius: 6px 6px 0 0;
  padding: 10px 32px;
  font-size: 16px;
  color: #444;
  font-weight: 500;
  cursor: pointer;
  outline: none;
  box-shadow: 0 1px 2px #0001;
  margin-bottom: -2px;
  border-bottom: 2px solid transparent;
  transition: background 0.2s, color 0.2s, border-bottom 0.2s;
}
.tab-btn.active {
  background: #fff;
  color: #222;
  font-weight: 700;
  border-bottom: 2px solid #e0e0e0;
  box-shadow: 0 2px 8px #0001;
}
.overview-box {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px #0001;
  margin: 0 auto 32px auto;
  max-width: 1500px; /* Or a larger value */
  padding: 32px 32px 28px 32px;
}
.overview-title {
  font-size: 22px;
  font-weight: 700;
  color: #554c2a;
  margin-bottom: 2px;
}
.overview-desc {
  color: #a49c8c;
  font-size: 15px;
  margin-bottom: 22px;
}
.overview-cards {
  display: flex;
  gap: 24px;
  margin-top: 18px;
}

.overview-actions {
  display: flex;
  justify-content: center;
  margin-top: 32px;
}

.review-btn {
  background: linear-gradient(90deg, #236a3a 0%, #3bb54a 100%);
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border: none;
  border-radius: 12px;
  padding: 16px 32px;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 8px;
}

.review-btn:hover {
  background: linear-gradient(90deg, #1e5631 0%, #2ecc71 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0,0,0,0.15);
}

.review-btn:active {
  transform: translateY(0);
}

.review-btn .btn-icon {
  font-size: 20px;
}

.finish-review-btn {
  background: linear-gradient(90deg, #ff9500 0%, #ff6b35 100%);
  color: #fff;
  font-size: 18px;
  font-weight: bold;
  border: none;
  border-radius: 12px;
  padding: 16px 32px;
  cursor: pointer;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: 16px;
}

.finish-review-btn:hover {
  background: linear-gradient(90deg, #e67e22 0%, #d35400 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(255,149,0,0.3);
}

.finish-review-btn:active {
  transform: translateY(0);
}

.finish-review-btn .btn-icon {
  font-size: 20px;
}


.overview-card {
  flex: 1;
  background: #fcfcfb;
  border-radius: 10px;
  border: 1.5px solid #f2f1ee;
  padding: 24px 32px 18px 32px;
  display: flex;
  flex-direction: column;
  align-items: flex-start;
}
.card-icon {
  font-size: 16px;
  color: #a68c4a;
  font-weight: 600;
  margin-bottom: 8px;
}
.card-main {
  font-size: 28px;
  font-weight: 700;
  color: #222;
  margin-bottom: 2px;
}
.card-desc {
  font-size: 15px;
  color: #a49c8c;
}
.documents-box {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px #0001;
  margin: 0 auto 32px auto;
  max-width: 1550px; /* Or a larger value */
  padding: 0 0 18px 0;
}
.doc-table {
  width: 100%;
  border-collapse: collapse;
  background: #fff;
}
/* Document History 美化样式 */
.document-history-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 32px;
  padding: 24px 0;
  border-bottom: 2px solid #f0f0f0;
}

.history-icon {
  font-size: 32px;
  color: #a68c4a;
}

.history-title {
  font-size: 24px;
  font-weight: bold;
  color: #222;
  margin: 0;
}

.history-desc {
  color: #666;
  font-size: 16px;
  margin: 0;
}

.history-loading {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 40px;
  color: #666;
  font-size: 16px;
}

.loading-spinner {
  width: 20px;
  height: 20px;
  border: 2px solid #f3f3f3;
  border-top: 2px solid #a68c4a;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.history-error {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px;
  background: #fff5f5;
  border: 1px solid #fed7d7;
  border-radius: 8px;
  color: #c53030;
  font-size: 16px;
}

.error-icon {
  font-size: 20px;
}

.history-content {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.history-empty {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  text-align: center;
  background: #fafafa;
  border-radius: 12px;
  border: 2px dashed #e0e0e0;
}

.empty-icon {
  font-size: 48px;
  color: #ccc;
  margin-bottom: 16px;
}

.empty-title {
  font-size: 20px;
  font-weight: bold;
  color: #666;
  margin-bottom: 8px;
}

.empty-desc {
  font-size: 16px;
  color: #999;
}

.doc-table {
  width: 100%;
  border-collapse: collapse;
  background: #fff;
}

.doc-table th, .doc-table td {
  border: none;
  padding: 16px 12px;
  text-align: left;
  font-size: 15px;
  vertical-align: middle;
}
.doc-table th {
  color: #a68c4a;
  font-weight: 700;
  background: #faf7ef;
  border-bottom: 2px solid #e0e0e0;
  padding: 20px 16px;
  font-size: 16px;
}

.history-row {
  transition: background-color 0.2s ease;
}

.history-row:hover {
  background-color: #f8f9fa;
}

.filename-cell {
  font-weight: 600;
  color: #222;
  max-width: 200px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.time-cell {
  color: #666;
  font-size: 14px;
}

.user-cell {
  color: #333;
  font-weight: 500;
}

.access-cell {
  text-align: center;
}

.download-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: linear-gradient(90deg, #236a3a 0%, #3bb54a 100%);
  color: #fff;
  text-decoration: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 600;
  transition: all 0.2s ease;
  box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.download-btn:hover {
  background: linear-gradient(90deg, #1e5631 0%, #2ecc71 100%);
  transform: translateY(-1px);
  box-shadow: 0 4px 8px rgba(0,0,0,0.15);
}

.download-btn .btn-icon {
  font-size: 16px;
}
.doc-table tr:not(:last-child) td {
  border-bottom: 1px solid #f2f1ee;
}
.action-link {
  color: #3a6fd8;
  margin-right: 8px;
  text-decoration: underline;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
}
.sort-arrow {
  font-size: 13px;
  color: #c2b48c;
  margin-left: 2px;
}
/* History Tab 样式 */
.history-tab-box {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px #0001;
  margin: 0 auto 32px auto;
  max-width: 1550px;
  padding: 0 0 18px 0;
}

.history-tab-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 32px;
  padding: 24px 0;
  border-bottom: 2px solid #f0f0f0;
}

.history-tab-icon {
  font-size: 32px;
  color: #a68c4a;
}

.history-tab-title {
  font-size: 24px;
  font-weight: bold;
  color: #222;
  margin: 0;
}

.history-tab-desc {
  color: #666;
  font-size: 16px;
  margin: 0;
}

/* History Cards 样式 */
.history-cards {
  display: flex;
  flex-direction: column;
  gap: 16px;
  padding: 20px;
}

.history-card {
  background: #fff;
  border: 1px solid #e0e0e0;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
  transition: all 0.3s ease;
}

.history-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 16px rgba(0,0,0,0.15);
  border-color: #a68c4a;
}

.history-card-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.file-icon {
  font-size: 32px;
  color: #a68c4a;
}

.file-info {
  flex: 1;
}

.filename {
  font-size: 18px;
  font-weight: 600;
  color: #222;
  margin-bottom: 4px;
}

.upload-time {
  font-size: 14px;
  color: #666;
}

.access-badge {
  padding: 6px 12px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.history-card-body {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.uploader-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.uploader-info .label {
  color: #666;
  font-size: 14px;
  font-weight: 500;
}

.uploader-info .value {
  color: #222;
  font-size: 14px;
  font-weight: 600;
}

.card-actions {
  display: flex;
  gap: 12px;
}

.placeholder-box {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px #0001;
  margin: 0 auto 32px auto;
  max-width: 1100px;
  padding: 48px 0;
  text-align: center;
}
.placeholder-text {
  color: #a49c8c;
  font-size: 20px;
  font-weight: 600;
}

/* Approval Process 样式 */
.approval-process-box {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px #0001;
  margin: 0 auto 32px auto;
  max-width: 800px;
  padding: 40px;
}

.approval-title {
  font-size: 24px;
  font-weight: bold;
  color: #222;
  margin-bottom: 8px;
}

.approval-desc {
  color: #666;
  font-size: 16px;
  margin-bottom: 32px;
}

.approval-content {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.approval-info {
  background: #f8f8f7;
  border-radius: 8px;
  padding: 24px;
  border: 1px solid #eceae6;
}

.approval-info .info-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  font-size: 16px;
}

.approval-info .info-item:last-child {
  margin-bottom: 0;
}

.approval-info .label {
  color: #666;
  font-weight: 500;
}

.approval-info .value {
  color: #222;
  font-weight: 600;
}

.approval-actions {
  display: flex;
  justify-content: center;
  gap: 24px;
}

.reject-btn, .approve-btn {
  padding: 16px 32px;
  font-size: 18px;
  font-weight: bold;
  border: none;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s ease;
  display: flex;
  align-items: center;
  gap: 8px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}

.reject-btn {
  background: linear-gradient(90deg, #dc3545 0%, #c82333 100%);
  color: #fff;
}

.reject-btn:hover {
  background: linear-gradient(90deg, #c82333 0%, #bd2130 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(220,53,69,0.3);
}

.approve-btn {
  background: linear-gradient(90deg, #28a745 0%, #20c997 100%);
  color: #fff;
}

.approve-btn:hover {
  background: linear-gradient(90deg, #20c997 0%, #17a2b8 100%);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(40,167,69,0.3);
}

.reject-btn:active, .approve-btn:active {
  transform: translateY(0);
}

.reject-btn .btn-icon, .approve-btn .btn-icon {
  font-size: 20px;
}
.public-comments-centered {
  max-width: 1500px; /* Or a larger value */
  margin: 32px auto 0 auto;
  background: #fff;
  border-radius: 14px;
  box-shadow: 0 2px 8px #0001;
  padding: 32px 32px 28px 32px;
  border: 1.5px solid #f2f1ee;
}
.public-comments-title {
  font-size: 28px;
  font-weight: 700;
  color: #635844;
  margin-bottom: 8px;
  text-align: left;
}
.public-comments-desc {
  color: #8b8068;
  font-size: 18px;
  margin-bottom: 22px;
  text-align: left;
}

.ai-error-tip {
  display: flex;
  align-items: center;
  justify-content: center;
  background: #fff7e6;
  color: #b26a00;
  border: 1.5px solid #ffe0b2;
  border-radius: 8px;
  font-size: 18px;
  padding: 18px 0;
  margin-bottom: 12px;
  font-weight: 600;
}
.ai-error-fail {
  background: #fff0f0;
  color: #c0392b;
  border: 1.5px solid #f5b7b1;
}

.network-error {
  background: linear-gradient(135deg, #ff6b6b 0%, #ee5a52 100%);
  color: #fff;
  border: 2px solid #ff4757;
  box-shadow: 0 4px 12px rgba(255, 107, 107, 0.3);
  font-weight: 700;
  text-shadow: 0 1px 2px rgba(0,0,0,0.1);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0% { transform: scale(1); }
  50% { transform: scale(1.02); }
  100% { transform: scale(1); }
}

.submitting-loading {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-left: 18px;
  padding: 8px 16px;
  background: linear-gradient(135deg, #e8f5e8 0%, #d4edda 100%);
  border: 1.5px solid #28a745;
  border-radius: 20px;
  box-shadow: 0 2px 8px rgba(40, 167, 69, 0.2);
  animation: slideIn 0.3s ease-out;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(-10px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.loading-spinner-small {
  width: 16px;
  height: 16px;
  border: 2px solid #e8f5e8;
  border-top: 2px solid #28a745;
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.loading-text {
  color: #155724;
  font-size: 14px;
  font-weight: 600;
  letter-spacing: 0.5px;
}
.ai-error-icon {
  font-size: 22px;
  margin-right: 8px;
}
.ai-error-text {
  font-size: 18px;
}
.modal-title {
  font-size: 28px;
  font-weight: 800;
  color: #554c2a;
  text-align: left;
  letter-spacing: 0.5px;
  margin-bottom: 2px;
}
.modal-footer {
  display: flex;
  justify-content: flex-end;
  padding: 18px 32px 18px 32px;
  border-top: 1.5px solid #eee;
}
.modal-close-btn {
  background: #236a3a;
  color: #fff;
  font-size: 16px;
  border: none;
  border-radius: 22px;
  padding: 10px 36px;
  font-weight: 700;
  cursor: pointer;
  box-shadow: 0 1px 2px #0001;
  transition: background 0.2s;
}
.modal-close-btn:hover {
  background: #1bbf4c;
}
.ai-suggestion-btn {
  position: absolute;
  right: 18px;
  bottom: 10px;
  background: #236a3a;
  color: #fff;
  border: none;
  border-radius: 6px;
  padding: 4px 16px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 1px 2px #0001;
  transition: background 0.2s;
}
.ai-suggestion-btn:hover {
  background: #1bbf4c;
}
.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0,0,0,0.18);
  z-index: 1000;
  display: flex;
  align-items: center;
  justify-content: center;
}
.modal-dialog {
  width: 90vw;
  max-width: 1200px;
  min-width: 800px;
  height: 80vh;
  max-height: 90vh;
  min-height: 600px;
  border-radius: 18px;
  box-shadow: 0 8px 32px rgba(60,60,60,0.18);
  background: #fff;
  padding: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}
.modal-header {
  position: relative;
  font-size: 2rem;
  font-weight: bold;
  color: #4a3c1a;
  padding: 32px 32px 12px 32px;
  background: #f8f9fa;
  border-radius: 18px 18px 0 0;
  border-bottom: 1.5px solid #e9ecef;
}

.modal-close {
  position: absolute;
  top: 18px;
  right: 24px;
  font-size: 2.2rem;
  color: #888;
  font-weight: bold;
  cursor: pointer;
  background: #fff;
  border-radius: 50%;
  width: 38px;
  height: 38px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.18s, color 0.18s, box-shadow 0.18s;
  box-shadow: 0 2px 8px #0001;
  z-index: 2;
  border: none;
  outline: none;
}
.modal-close:hover {
  background: #ffebe6;
  color: #c0392b;
  box-shadow: 0 4px 16px #ff6b6b22;
}
.modal-body {
  flex: 1;
  padding: 0 32px 32px 32px;
  overflow-y: auto;
  background: #f5f7fa;
}

/* 比对头部 */
.comparison-header {
  background: linear-gradient(90deg, #205120 0%, #388e3c 100%);
  color: #fff;
  padding: 18px 28px;
  font-size: 1.2rem;
  font-weight: 700;
  border-radius: 14px 14px 0 0;
  margin-bottom: 0;
  letter-spacing: 1px;
}

/* 比对内容区 */
.comparison-content {
  display: flex;
  gap: 32px;
  min-height: 400px;
  background: #f8f9fa;
  border-radius: 0 0 14px 14px;
  box-shadow: 0 2px 8px rgba(60,60,60,0.06);
  padding: 0 18px 18px 18px;
}

/* 左右面板 */
.comparison-panel {
  flex: 1;
  background: #fff;
  border-radius: 12px;
  border: 1.5px solid #e9ecef;
  box-shadow: 0 1px 4px rgba(60,60,60,0.04);
  display: flex;
  flex-direction: column;
  min-width: 350px;
  margin-top: 18px;
  margin-bottom: 8px;
}
.comparison-panel:not(:last-child) {
  margin-right: 12px;
}

/* 面板头部统计 */
.panel-header {
  background: #f8f9fa;
  padding: 12px 18px;
  border-bottom: 1.5px solid #e9ecef;
  display: flex;
  gap: 10px;
  align-items: center;
  font-weight: 600;
  font-size: 1rem;
  border-radius: 12px 12px 0 0;
}
.panel-label {
  color: #205120;
  font-size: 1.1rem;
  font-weight: 700;
  margin-right: 8px;
}
.removal-count, .addition-count, .unchanged-count, .total-count {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 0.95rem;
  font-weight: 600;
  margin-right: 4px;
}
.removal-count { background: #ff6b6b; color: #fff; }
.addition-count { background: #51cf66; color: #fff; }
.unchanged-count { background: #6c757d; color: #fff; }
.total-count { background: #495057; color: #fff; }

/* 行内容 */
.panel-content {
  padding: 18px 12px 12px 12px;
  max-height: 420px;
  overflow-y: auto;
  font-family: 'JetBrains Mono', 'Courier New', monospace;
  font-size: 1.15rem;
  line-height: 2.1;
}
.content-line {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 4px 0;
  border-radius: 6px;
  margin-bottom: 2px;
  transition: background-color 0.2s;
  font-size: 1.1rem;
}
.content-line.removed {
  background: #fff5f5;
  border-left: 4px solid #ff6b6b;
  color: #d63031;
}
.content-line.added {
  background: #f0fff4;
  border-left: 4px solid #51cf66;
  color: #00b894;
  font-weight: 600;
}
.content-line.unchanged {
  background: #f8f9fa;
  border-left: 4px solid #6c757d;
  color: #495057;
}
.line-number {
  color: #999;
  font-size: 1rem;
  min-width: 32px;
  text-align: right;
  user-select: none;
  font-weight: 500;
}
.line-text {
  flex: 1;
  word-break: break-word;
  font-size: 1.1rem;
}
.line-status {
  margin-left: 8px;
  font-size: 1.1rem;
  font-weight: bold;
  user-select: none;
}
.content-line.removed .line-status { color: #ff6b6b; }
.content-line.added .line-status { color: #51cf66; }
.content-line.unchanged .line-status { color: #6c757d; }

/* 分隔条 */
.context-separator {
  margin: 18px 0 8px 0;
  padding: 10px 14px;
  background: #e9ecef;
  border-radius: 8px;
  border-left: 4px solid #6c757d;
  font-size: 1rem;
}
.separator-text {
  color: #6c757d;
  font-size: 0.98rem;
  font-weight: 500;
  font-style: italic;
}

/* AI建议内容卡片化美化 */
.ai-suggestion-content-pre {
  background: #fdf3e6;
  border-radius: 10px;
  border: 1.5px solid #f5e2c8;
  padding: 18px 20px 14px 20px;
  font-size: 16px;
  color: #444;
  margin-bottom: 18px;
  white-space: pre-wrap;
  word-break: break-all;
  line-height: 1.7;
}
.modal-footer {
  display: flex;
  justify-content: flex-end;
  padding: 18px 32px 18px 32px;
  border-top: 1.5px solid #eee;
}

/* 弹窗loading容器样式 */
.modal-loading-container {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 200px;
  background: linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%);
  border-radius: 12px;
  border: 1px solid #dee2e6;
  margin: 20px 0;
  box-shadow: inset 0 2px 4px rgba(0,0,0,0.05);
}

/* 在样式末尾添加 */
.orange-card {
  background: linear-gradient(90deg, #ffe5b4 0%, #ffd580 100%);
  border: 1.5px solid #ffb84d;
}
.green-card {
  background: linear-gradient(90deg, #eafbe9 0%, #b6f5c9 100%);
  border: 1.5px solid #4ade80;
}

/* 比对样式 */
.comparison-container {
  background: #f8f9fa;
  border-radius: 12px;
  border: 1px solid #e9ecef;
  margin-bottom: 20px;
  overflow: hidden;
}

.comparison-header {
  background: linear-gradient(135deg, #205120 0%, #388e3c 100%);
  color: white;
  padding: 16px 20px;
  font-weight: 600;
  font-size: 16px;
}

.comparison-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.comparison-content {
  display: flex;
  gap: 0;
  min-height: 300px;
}

.comparison-panel {
  flex: 1;
  background: white;
  border-right: 1px solid #e9ecef;
}

.comparison-panel:last-child {
  border-right: none;
}

.panel-header {
  background: #f8f9fa;
  padding: 12px 16px;
  border-bottom: 1px solid #e9ecef;
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 600;
  font-size: 14px;
}

.panel-label {
  color: #333;
}

.removal-count {
  background: #ff6b6b;
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.addition-count {
  background: #51cf66;
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.unchanged-count {
  background: #6c757d;
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.total-count {
  background: #495057;
  color: white;
  padding: 4px 8px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 500;
}

.panel-content {
  padding: 16px;
  max-height: 400px;
  overflow-y: auto;
  font-family: 'Courier New', monospace;
  font-size: 14px;
  line-height: 1.6;
}

.content-line {
  display: flex;
  align-items: flex-start;
  gap: 12px;
  padding: 2px 0;
  transition: background-color 0.2s;
}

.content-line.removed {
  background: #fff5f5;
  border-left: 3px solid #ff6b6b;
  padding-left: 8px;
}

.content-line.added {
  background: #f0fff4;
  border-left: 3px solid #51cf66;
  padding-left: 8px;
}

.content-line.unchanged {
  background: #f8f9fa;
  border-left: 3px solid #6c757d;
  padding-left: 8px;
}

.line-number {
  color: #999;
  font-size: 12px;
  min-width: 30px;
  text-align: right;
  user-select: none;
}

.line-text {
  color: #333;
  flex: 1;
  word-break: break-word;
}

.content-line.removed .line-text {
  color: #d63031;
  text-decoration: line-through;
}

.content-line.added .line-text {
  color: #00b894;
  font-weight: 500;
}

.content-line.unchanged .line-text {
  color: #495057;
  font-weight: 400;
}

.line-status {
  margin-left: 8px;
  font-size: 12px;
  font-weight: bold;
  user-select: none;
}

.content-line.removed .line-status {
  color: #ff6b6b;
}

.content-line.added .line-status {
  color: #51cf66;
}

.content-line.unchanged .line-status {
  color: #6c757d;
}

.context-separator {
  margin: 16px 0 8px 0;
  padding: 8px 12px;
  background: #e9ecef;
  border-radius: 6px;
  border-left: 4px solid #6c757d;
}

.separator-text {
  color: #6c757d;
  font-size: 12px;
  font-weight: 500;
  font-style: italic;
}
</style> 
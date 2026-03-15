import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { API_BASE_URL, API_ENDPOINTS, authenticatedFetch } from '../config/api.js'

export const useStandardStore = defineStore('standard', () => {
  // 状态数据
  const currentStandard = ref(null)
  const stageProgress = ref([])
  const loading = ref(false)
  const error = ref(null)

  // 计算属性
  const currentStage = computed(() => {
    return stageProgress.value.find(stage => stage.status === 'in_progress')?.name || 'draft_proposal'
  })

  const completedStages = computed(() => {
    return stageProgress.value.filter(stage => stage.status === 'completed')
  })

  const pendingStages = computed(() => {
    return stageProgress.value.filter(stage => stage.status === 'not_started')
  })

  // 获取标准流程状态
  const fetchStandardProgress = async (standardId) => {
    loading.value = true
    error.value = null
    
    try {
      const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.STANDARDS_PROGRESS}/${standardId}/progress`)
      
      const data = await response.json()
      
      if (data.code === 200) {
        stageProgress.value = data.data.stages
        currentStandard.value = data.data
      } else {
        error.value = data.message
      }
    } catch (err) {
      error.value = '网络错误，无法获取流程状态'
    } finally {
      loading.value = false
    }
  }

  // 更新阶段状态
  const updateStageStatus = async (standardId, stageName, status, endDate = null) => {
    try {
      const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.STANDARDS_STAGE}/${standardId}/stage/${stageName}`, {
        method: 'PUT',
        body: JSON.stringify({ status, end_date: endDate })
      })
      
      const data = await response.json()
      
      if (data.code === 200) {
        // 重新获取最新状态
        await fetchStandardProgress(standardId)
        return true
      } else {
        error.value = data.message
        return false
      }
    } catch (err) {
      error.value = '网络错误，无法更新状态'
      return false
    }
  }

  // 获取阶段详情
  const fetchStageDetails = async (standardId, stageName) => {
    try {
      const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.STANDARDS_STAGE_DETAILS}/${standardId}/stage/${stageName}/details`)
      
      const data = await response.json()
      
      if (data.code === 200) {
        return data.data
      } else {
        error.value = data.message
        return null
      }
    } catch (err) {
      error.value = '网络错误，无法获取阶段详情'
      return null
    }
  }

  // 重置状态
  const resetState = () => {
    currentStandard.value = null
    stageProgress.value = []
    loading.value = false
    error.value = null
  }

  return {
    // 状态
    currentStandard,
    stageProgress,
    loading,
    error,
    
    // 计算属性
    currentStage,
    completedStages,
    pendingStages,
    
    // 方法
    fetchStandardProgress,
    updateStageStatus,
    fetchStageDetails,
    resetState
  }
}) 
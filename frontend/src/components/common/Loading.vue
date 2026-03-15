<template>
  <div :class="containerClass">
    <!-- 基础Spinner -->
    <div v-if="type === 'spinner'" :class="spinnerClass"></div>
    
    <!-- 脉冲效果 -->
    <div v-else-if="type === 'pulse'" class="loading-pulse"></div>
    
    <!-- 波浪效果 -->
    <div v-else-if="type === 'wave'" class="loading-wave">
      <span></span>
      <span></span>
      <span></span>
      <span></span>
      <span></span>
    </div>
    
    <!-- 点状效果 -->
    <div v-else-if="type === 'dots'" class="loading-dots">
      <span></span>
      <span></span>
      <span></span>
    </div>
    
    <!-- 骨架屏效果 -->
    <div v-else-if="type === 'skeleton'" class="loading-skeleton" :style="skeletonStyle"></div>
    
    <!-- 文本 -->
    <div v-if="text" :class="textClass">{{ text }}</div>
  </div>
</template>

<script>
export default {
  name: 'Loading',
  props: {
    // loading类型: spinner, pulse, wave, dots, skeleton
    type: {
      type: String,
      default: 'spinner',
      validator: value => ['spinner', 'pulse', 'wave', 'dots', 'skeleton'].includes(value)
    },
    // 容器类型: container, inline, minimal
    container: {
      type: String,
      default: 'container',
      validator: value => ['container', 'inline', 'minimal'].includes(value)
    },
    // 尺寸: small, normal, large
    size: {
      type: String,
      default: 'normal',
      validator: value => ['small', 'normal', 'large'].includes(value)
    },
    // 显示文本
    text: {
      type: String,
      default: ''
    },
    // 骨架屏的样式
    skeletonStyle: {
      type: Object,
      default: () => ({})
    }
  },
  computed: {
    containerClass() {
      const classes = []
      
      if (this.container === 'container') {
        classes.push('loading-container')
      } else if (this.container === 'inline') {
        classes.push('loading-container-inline')
      } else if (this.container === 'minimal') {
        classes.push('loading-container-minimal')
      }
      
      return classes.join(' ')
    },
    
    spinnerClass() {
      const classes = ['loading-spinner']
      
      if (this.size === 'small') {
        classes.push('loading-spinner-small')
      } else if (this.size === 'large') {
        classes.push('loading-spinner-large')
      }
      
      return classes.join(' ')
    },
    
    textClass() {
      const classes = ['loading-text']
      
      if (this.container === 'minimal') {
        classes.push('loading-text-minimal')
      } else if (this.container === 'inline') {
        classes.push('loading-text-small')
      }
      
      return classes.join(' ')
    }
  }
}
</script>

<style scoped>
/* 组件特定样式可以在这里添加 */
</style> 
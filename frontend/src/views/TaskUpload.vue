<template>
  <div class="task-upload">
    <!-- Hero Section -->
    <section class="hero" v-if="task">
      <h1 class="hero-title">{{ task.title }}</h1>
      <p v-if="task.description" class="hero-subtitle">
        {{ task.description }}
      </p>
      
      <div class="task-limits">
        <div class="limit-item">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M12 8V12L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
          </svg>
          <span>{{ task.deadline ? formatDeadline(task.deadline) : '无截止时间' }}</span>
        </div>
        <div class="limit-item">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
          </svg>
          <span>{{ task.file_count }} / {{ task.max_file_count || '不限' }} 个文件</span>
        </div>
        <div class="limit-item">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M12 2L2 7L12 12L22 7L12 2Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span>{{ getTypeLabels(task.allowed_file_types_list).join('、') }}</span>
        </div>
        <div class="limit-item">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M4 12V19C4 20.1 4.9 21 6 21H18C19.1 21 20 20.1 20 19V12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M16 12L12 6L8 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span>单文件最大 {{ task.max_file_size_mb }}MB</span>
        </div>
      </div>
    </section>
    
    <!-- Main Content -->
    <main class="main" v-loading="loading">
      <div class="content-wrapper">
        <div v-if="task && !task.is_active" class="closed-overlay">
          <div class="closed-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 15V17M12 7V13M21 12C21 16.9706 16.9706 21 12 21C7.02944 21 3 16.9706 3 12C3 7.02944 7.02944 3 12 3C16.9706 3 21 7.02944 21 12Z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </div>
          <h2>该收集已结束</h2>
          <p>抱歉，此文件收集任务已关闭或已截止</p>
        </div>
        
        <FileUpload 
          v-else-if="task" 
          :task="task"
          @success="handleUploadSuccess"
        />
        
        <div v-if="error" class="error-state">
          <div class="error-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 9V13M12 17H12.01M10.29 3.86L1.82 18C1.64053 18.307 1.54126 18.6529 1.54126 19.01C1.54126 19.3671 1.64053 19.713 1.82 20.02C2.00074 20.3249 2.26169 20.5758 2.57 20.74C2.87888 20.9076 3.22632 20.9856 3.58 20.97H20.42C20.7737 20.9856 21.1211 20.9076 21.43 20.74C21.7383 20.5758 21.9993 20.3249 22.18 20.02C22.3595 19.713 22.4587 19.3671 22.4587 19.01C22.4587 18.6529 22.3595 18.307 22.18 18L13.71 3.86C13.5277 3.55159 13.2673 3.29796 12.958 3.12997C12.6487 2.96199 12.303 2.8835 11.95 2.90999C11.597 2.8835 11.2513 2.96199 10.942 3.12997C10.6327 3.29796 10.3723 3.55159 10.19 3.86Z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <h2>任务不存在</h2>
          <p>抱歉，您访问的收集任务不存在或已被删除</p>
          <button class="home-btn" @click="goHome">返回首页</button>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useTaskStore } from '@/stores/task'
import FileUpload from '@/components/FileUpload.vue'

const route = useRoute()
const router = useRouter()
const taskStore = useTaskStore()

const task = ref(null)
const loading = ref(true)
const error = ref(false)

onMounted(() => {
  const taskCode = route.params.taskCode
  if (taskCode) {
    loadTask(taskCode)
  }
})

onBeforeUnmount(() => {
  taskStore.clearCurrentTask()
})

async function loadTask(taskCode) {
  loading.value = true
  error.value = false
  
  try {
    const data = await taskStore.fetchTaskByCode(taskCode)
    task.value = data
  } catch (e) {
    error.value = true
  } finally {
    loading.value = false
  }
}

function formatDeadline(dateStr) {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = date - now
  
  if (diff < 0) return '已截止'
  
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  if (days > 0) return `剩余 ${days} 天`
  
  const hours = Math.floor(diff / (1000 * 60 * 60))
  if (hours > 0) return `剩余 ${hours} 小时`
  
  const minutes = Math.floor(diff / (1000 * 60))
  return `剩余 ${minutes} 分钟`
}

function getTypeLabels(types) {
  const labelMap = {
    image: '图片',
    document: '文档',
    video: '视频',
    audio: '音频',
    archive: '压缩包',
    all: '全部'
  }
  return types.map(t => labelMap[t] || t)
}

function handleUploadSuccess() {
  if (task.value) {
    task.value.file_count++
  }
}

function goHome() {
  router.push('/')
}
</script>

<style lang="scss" scoped>
.task-upload {
  position: relative;
  z-index: 10;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.hero {
  position: relative;
  z-index: 10;
  text-align: center;
  padding: var(--space-8) var(--space-4) var(--space-6);
  
  @media (min-width: 768px) {
    padding: var(--space-12) var(--space-6) var(--space-8);
  }
}

.hero-title {
  font-size: 28px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: var(--space-3);
  letter-spacing: -0.03em;
  
  @media (min-width: 768px) {
    font-size: 40px;
    margin-bottom: var(--space-4);
  }
  
  @media (min-width: 1024px) {
    font-size: 48px;
  }
}

.hero-subtitle {
  font-size: 15px;
  color: var(--text-secondary);
  max-width: 600px;
  margin: 0 auto var(--space-6);
  
  @media (min-width: 768px) {
    font-size: 18px;
  }
}

.task-limits {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-3);
  max-width: 600px;
  margin: 0 auto;
}

.limit-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-4);
  background: var(--bg-card);
  border-radius: var(--radius-full);
  font-size: 12px;
  color: var(--text-secondary);
  border: 1px solid var(--border-light);
  
  svg {
    width: 14px;
    height: 14px;
    flex-shrink: 0;
  }
  
  @media (min-width: 768px) {
    font-size: 13px;
  }
}

.main {
  position: relative;
  z-index: 10;
  flex: 1;
  padding: 0 var(--space-4) var(--space-8);
  
  @media (min-width: 768px) {
    padding: 0 var(--space-6) var(--space-12);
  }
}

.content-wrapper {
  max-width: 600px;
  margin: 0 auto;
}

.closed-overlay {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  border: 1px solid var(--border-light);
  padding: var(--space-12) var(--space-6);
  text-align: center;
  box-shadow: var(--shadow-lg);
}

.closed-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto var(--space-4);
  background: rgba(156, 163, 175, 0.1);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  
  svg {
    width: 32px;
    height: 32px;
    color: var(--text-tertiary);
  }
}

.closed-overlay h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.closed-overlay p {
  font-size: 14px;
  color: var(--text-secondary);
}

.error-state {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  border: 1px solid var(--border-light);
  padding: var(--space-12) var(--space-6);
  text-align: center;
  box-shadow: var(--shadow-lg);
}

.error-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto var(--space-4);
  background: rgba(239, 68, 68, 0.1);
  border-radius: var(--radius-xl);
  display: flex;
  align-items: center;
  justify-content: center;
  
  svg {
    width: 32px;
    height: 32px;
    color: var(--danger-color);
  }
}

.error-state h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.error-state p {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: var(--space-6);
}

.home-btn {
  padding: var(--space-3) var(--space-6);
  background: var(--primary-gradient);
  color: white;
  border: none;
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5);
  }
}
</style>

<template>
  <div class="task-list">
    <section class="hero">
      <h1 class="hero-title">
        收集任务管理
      </h1>
      <p class="hero-subtitle">
        创建和管理文件收集任务，生成专属链接方便他人上传
      </p>
    </section>
    
    <main class="main">
      <div class="content-wrapper">
        <div class="action-bar">
          <button class="create-btn" @click="showCreateModal = true">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 5V19M5 12H19" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
            创建收集任务
          </button>
        </div>
        
        <div class="task-grid" v-loading="taskStore.loading">
          <TransitionGroup name="card">
            <div 
              v-for="task in taskStore.tasks" 
              :key="task.id" 
              class="task-card"
              @click="goToDetail(task.id)"
            >
              <div class="card-header">
                <h3 class="task-title">{{ task.title }}</h3>
                <span 
                  class="status-badge"
                  :class="{ 
                    'status-active': task.is_active, 
                    'status-closed': !task.is_active 
                  }"
                >
                  {{ task.is_active ? '进行中' : '已截止' }}
                </span>
              </div>
              
              <p v-if="task.description" class="task-desc">{{ task.description }}</p>
              
              <div class="task-meta">
                <div class="meta-item">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M12 8V12L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                  </svg>
                  <span>{{ task.deadline ? formatDeadline(task.deadline) : '无截止时间' }}</span>
                </div>
                <div class="meta-item">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
                  </svg>
                  <span>{{ task.file_count }} / {{ task.max_file_count || '不限' }} 个文件</span>
                </div>
              </div>
              
              <div class="card-footer">
                <div class="file-type-tags">
                  <span 
                    v-for="type in getTypeLabels(task.allowed_file_types_list)" 
                    :key="type" 
                    class="type-tag"
                  >
                    {{ type }}
                  </span>
                </div>
                <span class="size-limit">{{ task.max_file_size_mb }}MB</span>
              </div>
              
              <div class="card-actions" @click.stop>
                <button 
                  v-if="task.is_active"
                  class="action-btn btn-close"
                  @click="handleCloseTask(task)"
                >
                  关闭
                </button>
                <button 
                  v-else
                  class="action-btn btn-reopen"
                  @click="handleReopenTask(task)"
                >
                  开启
                </button>
                <button 
                  class="action-btn btn-copy"
                  @click="copyLink(task.task_code)"
                >
                  复制链接
                </button>
              </div>
            </div>
          </TransitionGroup>
          
          <div v-if="!taskStore.loading && taskStore.tasks.length === 0" class="empty-state">
            <div class="empty-icon">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M9 13h6m-3-3v6m-9 1V7a2 2 0 012-2h6l2 2h6a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </div>
            <h3>暂无收集任务</h3>
            <p>点击上方按钮创建你的第一个收集任务</p>
          </div>
        </div>
        
        <div v-if="taskStore.total > taskStore.pageSize" class="pagination">
          <button class="page-btn" :disabled="taskStore.page === 1" @click="changePage(taskStore.page - 1)">
            <svg viewBox="0 0 24 24" fill="none"><path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
          <div class="page-info">
            <span class="current">{{ taskStore.page }}</span> / <span>{{ totalPages }}</span>
          </div>
          <button class="page-btn" :disabled="taskStore.page === totalPages" @click="changePage(taskStore.page + 1)">
            <svg viewBox="0 0 24 24" fill="none"><path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
        </div>
      </div>
    </main>
    
    <TaskForm 
      v-if="showCreateModal" 
      @close="showCreateModal = false"
      @success="handleCreateSuccess"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useTaskStore } from '@/stores/task'
import TaskForm from '@/components/TaskForm.vue'

const router = useRouter()
const taskStore = useTaskStore()
const showCreateModal = ref(false)

const totalPages = computed(() => Math.ceil(taskStore.total / taskStore.pageSize))

onMounted(() => {
  taskStore.fetchTasks(1)
})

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

function goToDetail(taskId) {
  router.push(`/tasks/${taskId}`)
}

async function handleCloseTask(task) {
  try {
    await taskStore.closeTaskById(task.id)
    task.is_active = false
    ElMessage.success('任务已关闭')
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

async function handleReopenTask(task) {
  try {
    await taskStore.reopenTaskById(task.id)
    task.is_active = true
    ElMessage.success('任务已重新开启')
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

function copyLink(taskCode) {
  const link = `${window.location.origin}/c/${taskCode}`
  navigator.clipboard.writeText(link)
  ElMessage.success('链接已复制到剪贴板')
}

function changePage(page) {
  taskStore.fetchTasks(page)
}

function handleCreateSuccess() {
  showCreateModal.value = false
  taskStore.fetchTasks(1)
}
</script>

<style lang="scss" scoped>
.task-list {
  position: relative;
  z-index: 10;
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
  max-width: 500px;
  margin: 0 auto;
  
  @media (min-width: 768px) {
    font-size: 18px;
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
  max-width: 1100px;
  margin: 0 auto;
  display: flex;
  flex-direction: column;
  gap: var(--space-6);
  
  @media (min-width: 768px) {
    gap: var(--space-8);
  }
}

.action-bar {
  display: flex;
  justify-content: flex-end;
}

.create-btn {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-5);
  background: var(--primary-gradient);
  color: white;
  border: none;
  border-radius: var(--radius-md);
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  transition: all var(--transition-fast);
  
  svg {
    width: 18px;
    height: 18px;
  }
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5);
  }
}

.task-grid {
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-4);
  min-height: 200px;
  
  @media (min-width: 640px) {
    grid-template-columns: repeat(2, 1fr);
  }
  
  @media (min-width: 1024px) {
    grid-template-columns: repeat(3, 1fr);
  }
}

.task-card {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  border: 1px solid var(--border-light);
  padding: var(--space-5);
  cursor: pointer;
  transition: all var(--transition-base);
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  box-shadow: var(--shadow-lg);
  
  &:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-xl);
    border-color: var(--primary-color);
  }
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: var(--space-2);
}

.task-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.status-badge {
  flex-shrink: 0;
  padding: 4px 10px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
  
  &.status-active {
    background: rgba(16, 185, 129, 0.1);
    color: var(--success-color);
  }
  
  &.status-closed {
    background: rgba(156, 163, 175, 0.1);
    color: var(--text-tertiary);
  }
}

.task-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.task-meta {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

.meta-item {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  font-size: 12px;
  color: var(--text-secondary);
  
  svg {
    width: 14px;
    height: 14px;
    flex-shrink: 0;
  }
}

.card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: var(--space-3);
  border-top: 1px solid var(--border-light);
}

.file-type-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.type-tag {
  padding: 2px 8px;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  font-size: 11px;
  color: var(--text-secondary);
}

.size-limit {
  font-size: 11px;
  color: var(--text-tertiary);
  font-weight: 500;
}

.card-actions {
  display: flex;
  gap: var(--space-2);
  padding-top: var(--space-3);
  border-top: 1px solid var(--border-light);
}

.action-btn {
  flex: 1;
  padding: var(--space-2);
  border: none;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  
  &.btn-close {
    background: rgba(239, 68, 68, 0.1);
    color: var(--danger-color);
    
    &:hover {
      background: rgba(239, 68, 68, 0.2);
    }
  }
  
  &.btn-reopen {
    background: rgba(16, 185, 129, 0.1);
    color: var(--success-color);
    
    &:hover {
      background: rgba(16, 185, 129, 0.2);
    }
  }
  
  &.btn-copy {
    background: var(--bg-secondary);
    color: var(--text-secondary);
    
    &:hover {
      background: rgba(37, 99, 235, 0.1);
      color: var(--primary-color);
    }
  }
}

.empty-state {
  grid-column: 1 / -1;
  padding: var(--space-16) var(--space-4);
  text-align: center;
  
  .empty-icon {
    width: 64px;
    height: 64px;
    margin: 0 auto var(--space-4);
    background: var(--bg-secondary);
    border-radius: var(--radius-lg);
    display: flex;
    align-items: center;
    justify-content: center;
    
    svg {
      width: 32px;
      height: 32px;
      color: var(--text-tertiary);
    }
  }
  
  h3 {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
  }
  
  p {
    font-size: 14px;
    color: var(--text-secondary);
  }
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-4);
}

.page-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-card);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-sm);
  
  svg {
    width: 18px;
    height: 18px;
    color: var(--text-secondary);
  }
  
  &:hover:not(:disabled) {
    background: var(--primary-color);
    svg { color: white; }
  }
  
  &:disabled {
    opacity: 0.4;
    cursor: not-allowed;
  }
}

.page-info {
  font-size: 14px;
  color: var(--text-secondary);
  
  .current {
    font-weight: 600;
    color: var(--primary-color);
  }
}

.card-enter-active, .card-leave-active {
  transition: all var(--transition-base);
}

.card-enter-from {
  opacity: 0;
  transform: translateY(20px);
}

.card-leave-to {
  opacity: 0;
  transform: scale(0.95);
}
</style>

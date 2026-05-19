<template>
  <div class="task-detail">
    <section class="hero" v-if="taskStore.currentTask">
      <div class="content-wrapper">
        <button class="back-btn" @click="goBack">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          返回列表
        </button>
        
        <div class="task-header">
          <div class="header-left">
            <h1 class="task-title">{{ taskStore.currentTask.title }}</h1>
            <span 
              class="status-badge"
              :class="{ 
                'status-active': taskStore.currentTask.is_active, 
                'status-closed': !taskStore.currentTask.is_active 
              }"
            >
              {{ taskStore.currentTask.is_active ? '进行中' : '已截止' }}
            </span>
          </div>
          <div class="header-actions">
            <button 
              v-if="taskStore.currentTask.is_active"
              class="action-btn btn-close"
              @click="handleCloseTask"
            >
              关闭任务
            </button>
            <button 
              v-else
              class="action-btn btn-reopen"
              @click="handleReopenTask"
            >
              重新开启
            </button>
            <button class="action-btn btn-copy" @click="copyLink">
              复制链接
            </button>
          </div>
        </div>
        
        <p v-if="taskStore.currentTask.description" class="task-desc">
          {{ taskStore.currentTask.description }}
        </p>
        
        <div class="task-stats">
          <div class="stat-item">
            <div class="stat-value">{{ taskStore.currentTask.file_count }}</div>
            <div class="stat-label">已收集文件</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <div class="stat-value">{{ taskStore.currentTask.max_file_count || '不限' }}</div>
            <div class="stat-label">最大数量</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <div class="stat-value">{{ taskStore.currentTask.max_file_size_mb }}MB</div>
            <div class="stat-label">单文件大小</div>
          </div>
          <div class="stat-divider"></div>
          <div class="stat-item">
            <div class="stat-value">
              {{ taskStore.currentTask.deadline ? formatDate(taskStore.currentTask.deadline) : '无' }}
            </div>
            <div class="stat-label">截止时间</div>
          </div>
        </div>
        
        <div class="task-types">
          <span class="types-label">允许类型：</span>
          <span 
            v-for="type in getTypeLabels(taskStore.currentTask.allowed_file_types_list)" 
            :key="type" 
            class="type-tag"
          >
            {{ type }}
          </span>
        </div>
      </div>
    </section>
    
    <main class="main" v-loading="taskStore.loading">
      <div class="content-wrapper">
        <div class="file-list-section">
          <div class="section-header">
            <h2>收集的文件</h2>
            <span class="file-count">共 {{ taskStore.fileTotal }} 个文件</span>
          </div>
          
          <div class="file-list">
            <TransitionGroup name="list">
              <div 
                v-for="file in taskStore.taskFiles" 
                :key="file.id" 
                class="file-item"
              >
                <div class="file-icon">
                  <component :is="getFileIcon(file.file_type)" />
                </div>
                <div class="file-info">
                  <span class="file-name" :title="file.original_name">{{ file.original_name }}</span>
                  <div class="file-meta">
                    <span>{{ formatFileSize(file.file_size) }}</span>
                    <span class="meta-divider">·</span>
                    <span>{{ formatTime(file.created_at) }}</span>
                  </div>
                </div>
              </div>
            </TransitionGroup>
            
            <div v-if="!taskStore.loading && taskStore.taskFiles.length === 0" class="empty-state">
              <div class="empty-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
                </svg>
              </div>
              <h3>暂无文件</h3>
              <p>分享链接让他人上传文件到该任务</p>
            </div>
          </div>
          
          <div v-if="taskStore.fileTotal > taskStore.filePageSize" class="pagination">
            <button class="page-btn" :disabled="taskStore.filePage === 1" @click="changePage(taskStore.filePage - 1)">
              <svg viewBox="0 0 24 24" fill="none"><path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
            </button>
            <div class="page-info">
              <span class="current">{{ taskStore.filePage }}</span> / <span>{{ totalPages }}</span>
            </div>
            <button class="page-btn" :disabled="taskStore.filePage === totalPages" @click="changePage(taskStore.filePage + 1)">
              <svg viewBox="0 0 24 24" fill="none"><path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
            </button>
          </div>
        </div>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, markRaw, onBeforeUnmount } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Document, Picture, VideoPlay, Headset, FolderOpened } from '@element-plus/icons-vue'
import { useTaskStore } from '@/stores/task'

const route = useRoute()
const router = useRouter()
const taskStore = useTaskStore()

const totalPages = computed(() => Math.ceil(taskStore.fileTotal / taskStore.filePageSize))

onMounted(() => {
  const taskId = route.params.id
  if (taskId) {
    loadTaskData(taskId)
  }
})

onBeforeUnmount(() => {
  taskStore.clearCurrentTask()
})

async function loadTaskData(taskId) {
  try {
    await taskStore.fetchTaskDetail(taskId)
    await taskStore.fetchTaskFiles(taskId, 1)
  } catch (e) {
    ElMessage.error('任务不存在或加载失败')
    router.push('/tasks')
  }
}

function goBack() {
  router.push('/tasks')
}

async function handleCloseTask() {
  try {
    await taskStore.closeTaskById(taskStore.currentTask.id)
    ElMessage.success('任务已关闭')
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

async function handleReopenTask() {
  try {
    await taskStore.reopenTaskById(taskStore.currentTask.id)
    ElMessage.success('任务已重新开启')
  } catch (e) {
    ElMessage.error(e.message || '操作失败')
  }
}

function copyLink() {
  const link = `${window.location.origin}/c/${taskStore.currentTask.task_code}`
  navigator.clipboard.writeText(link)
  ElMessage.success('链接已复制到剪贴板')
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

function formatDate(dateStr) {
  const date = new Date(dateStr)
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`
}

function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024, sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

function formatTime(dateStr) {
  const date = new Date(dateStr), now = new Date(), diff = now - date
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + ' 分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + ' 小时前'
  if (diff < 604800000) return Math.floor(diff / 86400000) + ' 天前'
  return `${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`
}

function getFileIcon(mimeType) {
  if (!mimeType) return markRaw(Document)
  if (mimeType.startsWith('image/')) return markRaw(Picture)
  if (mimeType.startsWith('video/')) return markRaw(VideoPlay)
  if (mimeType.startsWith('audio/')) return markRaw(Headset)
  if (mimeType.includes('zip') || mimeType.includes('rar')) return markRaw(FolderOpened)
  return markRaw(Document)
}

function changePage(page) {
  taskStore.fetchTaskFiles(taskStore.currentTask.id, page)
}
</script>

<style lang="scss" scoped>
.task-detail {
  position: relative;
  z-index: 10;
}

.hero {
  position: relative;
  z-index: 10;
  padding: var(--space-6) var(--space-4) var(--space-8);
  
  @media (min-width: 768px) {
    padding: var(--space-8) var(--space-6) var(--space-10);
  }
}

.hero .content-wrapper {
  max-width: 900px;
  margin: 0 auto;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-4);
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  color: var(--text-secondary);
  font-size: 13px;
  cursor: pointer;
  margin-bottom: var(--space-4);
  transition: all var(--transition-fast);
  
  svg {
    width: 16px;
    height: 16px;
  }
  
  &:hover {
    background: var(--bg-secondary);
    color: var(--text-primary);
  }
}

.task-header {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
  
  @media (min-width: 768px) {
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
  }
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex-wrap: wrap;
}

.task-title {
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
  
  @media (min-width: 768px) {
    font-size: 32px;
  }
}

.status-badge {
  padding: 6px 14px;
  border-radius: var(--radius-full);
  font-size: 13px;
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

.header-actions {
  display: flex;
  gap: var(--space-2);
}

.action-btn {
  padding: var(--space-2) var(--space-4);
  border: none;
  border-radius: var(--radius-md);
  font-size: 13px;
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
    background: var(--bg-card);
    color: var(--text-secondary);
    border: 1px solid var(--border-light);
    
    &:hover {
      background: var(--primary-color);
      color: white;
      border-color: var(--primary-color);
    }
  }
}

.task-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: var(--space-6);
  max-width: 800px;
}

.task-stats {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-4);
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  padding: var(--space-6);
  margin-bottom: var(--space-4);
  border: 1px solid var(--border-light);
  
  @media (min-width: 768px) {
    grid-template-columns: repeat(4, 1fr);
  }
}

.stat-item {
  text-align: center;
}

.stat-value {
  font-size: 24px;
  font-weight: 700;
  color: var(--primary-color);
  margin-bottom: var(--space-1);
}

.stat-label {
  font-size: 12px;
  color: var(--text-secondary);
}

.stat-divider {
  display: none;
  
  @media (min-width: 768px) {
    display: block;
    width: 1px;
    background: var(--border-light);
    margin: 0 var(--space-2);
  }
}

.task-types {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  flex-wrap: wrap;
}

.types-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.type-tag {
  padding: 4px 12px;
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-full);
  font-size: 12px;
  color: var(--text-primary);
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
  max-width: 900px;
  margin: 0 auto;
}

.file-list-section {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  border: 1px solid var(--border-light);
  overflow: hidden;
}

.section-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-5);
  border-bottom: 1px solid var(--border-light);
  background: var(--bg-secondary);
  
  h2 {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }
  
  .file-count {
    font-size: 13px;
    color: var(--text-secondary);
  }
}

.file-list {
  min-height: 200px;
  max-height: 500px;
  overflow-y: auto;
}

.file-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-5);
  border-bottom: 1px solid var(--border-light);
  transition: background var(--transition-fast);
  
  &:last-child { border-bottom: none; }
  &:hover {
    background: var(--bg-secondary);
  }
  
  @media (min-width: 768px) {
    gap: var(--space-4);
    padding: var(--space-4) var(--space-6);
  }
}

.file-icon {
  width: 40px;
  height: 40px;
  background: linear-gradient(135deg, rgba(37, 99, 235, 0.1), rgba(14, 165, 233, 0.1));
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  
  :deep(svg) {
    width: 20px;
    height: 20px;
    color: var(--primary-color);
  }
  
  @media (min-width: 768px) {
    width: 44px;
    height: 44px;
    
    :deep(svg) {
      width: 22px;
      height: 22px;
    }
  }
}

.file-info {
  flex: 1;
  min-width: 0;
  
  .file-name {
    display: block;
    font-size: 13px;
    font-weight: 500;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 2px;
    
    @media (min-width: 768px) {
      font-size: 14px;
      margin-bottom: 4px;
    }
  }
  
  .file-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    font-size: 11px;
    color: var(--text-tertiary);
    
    @media (min-width: 768px) {
      font-size: 12px;
    }
  }
  
  .meta-divider {
    color: var(--border-default);
  }
}

.empty-state {
  padding: var(--space-12) var(--space-4);
  text-align: center;
  
  .empty-icon {
    width: 56px;
    height: 56px;
    margin: 0 auto var(--space-4);
    background: var(--bg-secondary);
    border-radius: var(--radius-lg);
    display: flex;
    align-items: center;
    justify-content: center;
    
    svg {
      width: 28px;
      height: 28px;
      color: var(--text-tertiary);
    }
  }
  
  h3 {
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
  }
  
  p {
    font-size: 13px;
    color: var(--text-secondary);
  }
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-4);
  border-top: 1px solid var(--border-light);
  background: var(--bg-secondary);
}

.page-btn {
  width: 32px;
  height: 32px;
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
    width: 16px;
    height: 16px;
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
  font-size: 13px;
  color: var(--text-secondary);
  
  .current {
    font-weight: 600;
    color: var(--primary-color);
  }
}

.list-enter-active, .list-leave-active {
  transition: all var(--transition-base);
}

.list-enter-from {
  opacity: 0;
  transform: translateX(-20px);
}

.list-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>

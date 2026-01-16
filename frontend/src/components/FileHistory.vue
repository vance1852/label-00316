<template>
  <div class="history-card">
    <div class="card-header">
      <div class="header-left">
        <div class="header-icon">
          <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
            <path d="M12 6V12L16 14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="header-text">
          <h2>上传历史</h2>
          <span class="file-count">{{ fileStore.total }} 个文件</span>
        </div>
      </div>
      <button class="refresh-btn" :class="{ 'is-loading': fileStore.loading }" @click="refreshList">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M1 4V10H7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M23 20V14H17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10M23 14L18.36 18.36A9 9 0 0 1 3.51 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>
    
    <div class="file-list" v-loading="fileStore.loading">
      <TransitionGroup name="list">
        <div v-for="file in fileStore.files" :key="file.id" class="file-item">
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
          <div class="file-type-badge">{{ getFileTypeLabel(file.file_type) }}</div>
          <button class="delete-btn" @click="confirmDelete(file)">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M3 6H5H21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              <path d="M19 6V20C19 21 18 22 17 22H7C6 22 5 21 5 20V6" stroke="currentColor" stroke-width="2"/>
              <path d="M8 6V4C8 3 9 2 10 2H14C15 2 16 3 16 4V6" stroke="currentColor" stroke-width="2"/>
            </svg>
          </button>
        </div>
      </TransitionGroup>
      
      <div v-if="!fileStore.loading && fileStore.files.length === 0" class="empty-state">
        <div class="empty-icon">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
          </svg>
        </div>
        <h3>暂无上传记录</h3>
        <p>上传的文件将显示在这里</p>
      </div>
    </div>
    
    <div v-if="fileStore.total > fileStore.pageSize" class="pagination">
      <button class="page-btn" :disabled="currentPage === 1" @click="changePage(currentPage - 1)">
        <svg viewBox="0 0 24 24" fill="none"><path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
      <div class="page-info">
        <span class="current">{{ currentPage }}</span> / <span>{{ totalPages }}</span>
      </div>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="changePage(currentPage + 1)">
        <svg viewBox="0 0 24 24" fill="none"><path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
      </button>
    </div>
    
    <Teleport to="body">
      <Transition name="modal">
        <div v-if="showDeleteModal" class="modal-overlay" @click="showDeleteModal = false">
          <div class="modal-content" @click.stop>
            <div class="modal-icon">!</div>
            <h3>确认删除</h3>
            <p>确定要删除 "{{ fileToDelete?.original_name }}" 吗？</p>
            <div class="modal-actions">
              <button class="btn-cancel" @click="showDeleteModal = false">取消</button>
              <button class="btn-confirm" @click="handleDelete">删除</button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, markRaw } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, Picture, VideoPlay, Headset, FolderOpened } from '@element-plus/icons-vue'
import { useFileStore } from '@/stores/file'

const fileStore = useFileStore()
const currentPage = ref(1)
const showDeleteModal = ref(false)
const fileToDelete = ref(null)
const totalPages = computed(() => Math.ceil(fileStore.total / fileStore.pageSize))

onMounted(() => { fileStore.fetchFiles(1) })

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

function getFileTypeLabel(mimeType) {
  if (!mimeType) return '文件'
  if (mimeType.startsWith('image/')) return '图片'
  if (mimeType.startsWith('video/')) return '视频'
  if (mimeType.startsWith('audio/')) return '音频'
  if (mimeType.includes('pdf')) return 'PDF'
  return '文件'
}

function refreshList() { fileStore.fetchFiles(currentPage.value) }
function changePage(page) { currentPage.value = page; fileStore.fetchFiles(page) }
function confirmDelete(file) { fileToDelete.value = file; showDeleteModal.value = true }

async function handleDelete() {
  if (!fileToDelete.value) return
  try {
    await fileStore.deleteFile(fileToDelete.value.id)
    ElMessage.success('删除成功')
    showDeleteModal.value = false
    fileToDelete.value = null
  } catch (error) { ElMessage.error(error.message || '删除失败') }
}
</script>

<style lang="scss" scoped>
.history-card {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--border-light);
  overflow: hidden;
}

.card-header {
  padding: var(--space-4) var(--space-4);
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border-light);
  background: var(--bg-secondary);
  
  @media (min-width: 768px) {
    padding: var(--space-6);
  }
}

.header-left {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  
  @media (min-width: 768px) {
    gap: var(--space-4);
  }
}

.header-icon {
  width: 40px;
  height: 40px;
  background: var(--primary-gradient);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  
  svg {
    width: 20px;
    height: 20px;
    color: white;
  }
  
  @media (min-width: 768px) {
    width: 44px;
    height: 44px;
    
    svg {
      width: 22px;
      height: 22px;
    }
  }
}

.header-text {
  h2 {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: 2px;
    
    @media (min-width: 768px) {
      font-size: 18px;
    }
  }
  
  .file-count {
    font-size: 12px;
    color: var(--text-secondary);
    
    @media (min-width: 768px) {
      font-size: 13px;
    }
  }
}

.refresh-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;
  
  svg {
    width: 18px;
    height: 18px;
    color: var(--text-secondary);
  }
  
  &:hover {
    background: var(--primary-color);
    svg { color: white; }
  }
  
  &.is-loading svg {
    animation: spin 1s linear infinite;
  }
  
  @media (min-width: 768px) {
    width: 40px;
    height: 40px;
    
    svg {
      width: 20px;
      height: 20px;
    }
  }
}

.file-list {
  min-height: 150px;
  max-height: 400px;
  overflow-y: auto;
  
  @media (min-width: 768px) {
    min-height: 200px;
    max-height: 500px;
  }
}

.file-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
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

.file-type-badge {
  display: none;
  padding: var(--space-1) var(--space-3);
  background: var(--bg-secondary);
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  flex-shrink: 0;
  
  @media (min-width: 640px) {
    display: block;
  }
}

.delete-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  flex-shrink: 0;
  
  svg {
    width: 16px;
    height: 16px;
    color: var(--text-tertiary);
  }
  
  &:hover {
    background: rgba(239, 68, 68, 0.1);
    svg { color: var(--danger-color); }
  }
  
  @media (min-width: 768px) {
    width: 36px;
    height: 36px;
    
    svg {
      width: 18px;
      height: 18px;
    }
  }
}

.empty-state {
  padding: var(--space-10) var(--space-4);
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
    
    @media (min-width: 768px) {
      width: 64px;
      height: 64px;
      
      svg {
        width: 32px;
        height: 32px;
      }
    }
  }
  
  h3 {
    font-size: 15px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);
    
    @media (min-width: 768px) {
      font-size: 16px;
    }
  }
  
  p {
    font-size: 13px;
    color: var(--text-secondary);
    
    @media (min-width: 768px) {
      font-size: 14px;
    }
  }
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-top: 1px solid var(--border-light);
  background: var(--bg-secondary);
  
  @media (min-width: 768px) {
    gap: var(--space-4);
    padding: var(--space-4) var(--space-6);
  }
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
  
  @media (min-width: 768px) {
    width: 36px;
    height: 36px;
    
    svg {
      width: 18px;
      height: 18px;
    }
  }
}

.page-info {
  font-size: 13px;
  color: var(--text-secondary);
  
  .current {
    font-weight: 600;
    color: var(--primary-color);
  }
  
  @media (min-width: 768px) {
    font-size: 14px;
  }
}

// Modal
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.5);
  backdrop-filter: blur(4px);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  padding: var(--space-4);
}

.modal-content {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  padding: var(--space-6);
  max-width: 360px;
  width: 100%;
  text-align: center;
  box-shadow: var(--shadow-xl);
  
  @media (min-width: 768px) {
    padding: var(--space-8);
    max-width: 400px;
  }
}

.modal-icon {
  width: 48px;
  height: 48px;
  margin: 0 auto var(--space-4);
  background: rgba(239, 68, 68, 0.1);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
  font-weight: 700;
  color: var(--danger-color);
  
  @media (min-width: 768px) {
    width: 56px;
    height: 56px;
    font-size: 28px;
  }
}

.modal-content h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
  
  @media (min-width: 768px) {
    font-size: 18px;
  }
}

.modal-content p {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: var(--space-5);
  word-break: break-all;
  
  @media (min-width: 768px) {
    font-size: 14px;
    margin-bottom: var(--space-6);
  }
}

.modal-actions {
  display: flex;
  gap: var(--space-3);
  
  button {
    flex: 1;
    padding: var(--space-3) var(--space-4);
    border-radius: var(--radius-md);
    font-size: 14px;
    font-weight: 500;
    cursor: pointer;
    transition: all var(--transition-fast);
  }
  
  .btn-cancel {
    background: var(--bg-secondary);
    border: 1px solid var(--border-default);
    color: var(--text-secondary);
    
    &:hover { background: var(--bg-primary); }
  }
  
  .btn-confirm {
    background: var(--danger-color);
    border: none;
    color: white;
    
    &:hover { background: #dc2626; }
  }
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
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

.modal-enter-active, .modal-leave-active {
  transition: all var(--transition-base);
  
  .modal-content {
    transition: all var(--transition-base);
  }
}

.modal-enter-from, .modal-leave-to {
  opacity: 0;
  
  .modal-content {
    transform: scale(0.9);
  }
}
</style>

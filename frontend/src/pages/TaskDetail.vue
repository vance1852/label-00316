<template>
  <div class="task-detail">
    <div class="detail-header">
      <button class="back-btn" @click="router.push({ name: 'TaskManage' })">
        <el-icon><ArrowLeft /></el-icon>
        <span>返回任务列表</span>
      </button>
    </div>

    <div v-if="task" class="detail-content">
      <div class="task-info-card">
        <div class="info-top">
          <div>
            <h1 class="task-title">{{ task.title }}</h1>
            <span class="status-tag" :class="task.is_expired ? 'closed' : 'active'">
              {{ task.is_expired ? '已截止' : '进行中' }}
            </span>
          </div>
          <div class="info-actions">
            <button
              class="action-btn"
              :class="task.status === 'active' ? 'close-btn' : 'reopen-btn'"
              @click="handleToggle"
            >
              {{ task.status === 'active' ? '关闭任务' : '重新开启' }}
            </button>
          </div>
        </div>

        <p v-if="task.description" class="task-desc">{{ task.description }}</p>

        <div class="info-meta">
          <div class="meta-item full-width">
            <span class="meta-label">收集链接</span>
            <div class="link-row">
              <span class="meta-value code-value" :title="shareLink">{{ shareLink }}</span>
              <button class="inline-copy-btn" @click="copyLink" title="复制链接">
                <el-icon><DocumentCopy /></el-icon>
              </button>
            </div>
          </div>
          <div v-if="task.deadline" class="meta-item">
            <span class="meta-label">截止时间</span>
            <span class="meta-value">{{ formatDate(task.deadline) }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">文件类型</span>
            <span class="meta-value">{{ formatAllowedTypes(task.allowed_file_types) }}</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">大小限制</span>
            <span class="meta-value">{{ task.max_file_size }}MB / 文件</span>
          </div>
          <div class="meta-item">
            <span class="meta-label">收集进度</span>
            <span class="meta-value">{{ task.collected_count }} / {{ task.max_file_count }}</span>
          </div>
        </div>

        <div class="progress-section">
          <div class="progress-bar">
            <div
              class="progress-fill"
              :style="{ width: Math.min((task.collected_count / task.max_file_count) * 100, 100) + '%' }"
            ></div>
          </div>
        </div>
      </div>

      <div class="files-card">
        <div class="card-header">
          <div class="header-left">
            <h2>收集的文件</h2>
            <span class="file-count">{{ total }} 个文件</span>
          </div>
          <button class="refresh-btn" :class="{ 'is-loading': filesLoading }" @click="fetchFiles">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M1 4V10H7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M23 20V14H17" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M20.49 9A9 9 0 0 0 5.64 5.64L1 10M23 14L18.36 18.36A9 9 0 0 1 3.51 15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </div>

        <div class="file-list" v-loading="filesLoading">
          <div v-for="file in files" :key="file.id" class="file-item">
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
            <button class="delete-btn" @click="confirmDeleteFile(file)">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M3 6H5H21" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M19 6V20C19 21 18 22 17 22H7C6 22 5 21 5 20V6" stroke="currentColor" stroke-width="2"/>
                <path d="M8 6V4C8 3 9 2 10 2H14C15 2 16 3 16 4V6" stroke="currentColor" stroke-width="2"/>
              </svg>
            </button>
          </div>

          <div v-if="!filesLoading && files.length === 0" class="empty-state">
            <div class="empty-icon">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M22 19C22 20.1 21.1 21 20 21H4C2.9 21 2 20.1 2 19V5C2 3.9 2.9 3 4 3H9L11 6H20C21.1 6 22 6.9 22 8V19Z" stroke="currentColor" stroke-width="2"/>
              </svg>
            </div>
            <h3>暂无文件</h3>
            <p>通过收集链接上传的文件将显示在这里</p>
          </div>
        </div>

        <div v-if="total > filePageSize" class="pagination">
          <button class="page-btn" :disabled="fileCurrentPage === 1" @click="changeFilePage(fileCurrentPage - 1)">
            <svg viewBox="0 0 24 24" fill="none"><path d="M15 18L9 12L15 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
          <div class="page-info">
            <span class="current">{{ fileCurrentPage }}</span> / <span>{{ fileTotalPages }}</span>
          </div>
          <button class="page-btn" :disabled="fileCurrentPage === fileTotalPages" @click="changeFilePage(fileCurrentPage + 1)">
            <svg viewBox="0 0 24 24" fill="none"><path d="M9 18L15 12L9 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>
          </button>
        </div>
      </div>
    </div>

    <div v-else-if="!loading" class="not-found">
      <h2>任务不存在</h2>
      <p>该收集任务可能已被删除</p>
      <button class="create-btn" @click="router.push({ name: 'TaskManage' })">返回任务列表</button>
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
              <button class="btn-confirm" @click="handleDeleteFile">删除</button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, markRaw } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Link, DocumentCopy, Document, Picture, VideoPlay, Headset, FolderOpened } from '@element-plus/icons-vue'
import { getTaskDetail, toggleTaskStatus, getTaskFiles } from '@/api/task'
import { deleteFile as deleteFileApi } from '@/api/file'

const route = useRoute()
const router = useRouter()

const task = ref(null)
const loading = ref(true)
const files = ref([])
const total = ref(0)
const filesLoading = ref(false)
const fileCurrentPage = ref(1)
const filePageSize = ref(10)
const fileTotalPages = computed(() => Math.ceil(total.value / filePageSize.value))

const showDeleteModal = ref(false)
const fileToDelete = ref(null)

const shareLink = computed(() => {
  if (!task.value) return ''
  return `${window.location.origin}/c/${task.value.code}`
})

onMounted(async () => {
  await fetchTask()
  if (task.value) await fetchFiles()
})

async function fetchTask() {
  loading.value = true
  try {
    const taskId = route.params.id
    const res = await getTaskDetail(taskId)
    task.value = res.data
  } catch (error) {
    ElMessage.error('获取任务信息失败')
  } finally {
    loading.value = false
  }
}

async function fetchFiles() {
  filesLoading.value = true
  try {
    const taskId = route.params.id
    const res = await getTaskFiles(taskId, {
      page: fileCurrentPage.value,
      page_size: filePageSize.value,
    })
    files.value = res.data.items
    total.value = res.data.total
  } catch (error) {
    ElMessage.error('获取文件列表失败')
  } finally {
    filesLoading.value = false
  }
}

function changeFilePage(page) {
  fileCurrentPage.value = page
  fetchFiles()
}

async function handleToggle() {
  try {
    await toggleTaskStatus(task.value.id)
    ElMessage.success(task.value.status === 'active' ? '任务已关闭' : '任务已重新开启')
    await fetchTask()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  }
}

async function copyLink() {
  try {
    await navigator.clipboard.writeText(shareLink.value)
    ElMessage.success('链接已复制到剪贴板')
  } catch {
    ElMessage.error('复制失败，请手动复制')
  }
}

function confirmDeleteFile(file) {
  fileToDelete.value = file
  showDeleteModal.value = true
}

async function handleDeleteFile() {
  if (!fileToDelete.value) return
  try {
    await deleteFileApi(fileToDelete.value.id)
    ElMessage.success('删除成功')
    showDeleteModal.value = false
    fileToDelete.value = null
    await fetchFiles()
    await fetchTask()
  } catch (error) {
    ElMessage.error(error.message || '删除失败')
  }
}

function formatDate(dateStr) {
  if (!dateStr) return ''
  const d = new Date(dateStr)
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')} ${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}`
}

function formatAllowedTypes(types) {
  if (!types || types.includes('all')) return '全部格式'
  const labels = { image: '图片', document: '文档', video: '视频', audio: '音频', archive: '压缩包' }
  return types.map(t => labels[t] || t).join('/')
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

function getFileTypeLabel(mimeType) {
  if (!mimeType) return '文件'
  if (mimeType.startsWith('image/')) return '图片'
  if (mimeType.startsWith('video/')) return '视频'
  if (mimeType.startsWith('audio/')) return '音频'
  if (mimeType.includes('pdf')) return 'PDF'
  return '文件'
}
</script>

<style lang="scss" scoped>
.task-detail {
  position: relative;
  z-index: 10;
  flex: 1;
  padding: 0 var(--space-4) var(--space-8);

  @media (min-width: 768px) {
    padding: 0 var(--space-6) var(--space-12);
  }
}

.detail-header {
  max-width: 900px;
  margin: var(--space-4) auto;
}

.back-btn {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-2) var(--space-3);
  background: var(--bg-card);
  border: 1px solid var(--border-light);
  border-radius: var(--radius-md);
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all var(--transition-fast);

  &:hover {
    color: var(--primary-color);
    border-color: var(--primary-color);
  }
}

.detail-content, .not-found {
  max-width: 900px;
  margin: 0 auto;
}

.task-info-card {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg), var(--shadow-glow);
  border: 1px solid var(--border-light);
  padding: var(--space-6);
  margin-bottom: var(--space-6);

  @media (min-width: 768px) {
    padding: var(--space-8);
  }
}

.info-top {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-4);
  margin-bottom: var(--space-3);
  flex-wrap: wrap;
}

.task-title {
  font-size: 22px;
  font-weight: 700;
  color: var(--text-primary);
  margin-bottom: var(--space-2);

  @media (min-width: 768px) {
    font-size: 26px;
  }
}

.status-tag {
  display: inline-block;
  padding: 2px 10px;
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 600;

  &.active {
    background: rgba(16, 185, 129, 0.1);
    color: var(--success-color);
  }

  &.closed {
    background: rgba(239, 68, 68, 0.1);
    color: var(--danger-color);
  }
}

.info-actions {
  display: flex;
  gap: var(--space-2);
  flex-wrap: wrap;
}

.action-btn {
  padding: var(--space-2) var(--space-4);
  border: none;
  border-radius: var(--radius-md);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);

  &.close-btn {
    background: rgba(245, 158, 11, 0.1);
    color: var(--warning-color);
    &:hover { background: rgba(245, 158, 11, 0.2); }
  }

  &.reopen-btn {
    background: rgba(16, 185, 129, 0.1);
    color: var(--success-color);
    &:hover { background: rgba(16, 185, 129, 0.2); }
  }
}

.task-desc {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: var(--space-4);
}

.info-meta {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-3) var(--space-4);
  margin-bottom: var(--space-4);

  @media (min-width: 768px) {
    grid-template-columns: repeat(4, 1fr);
  }
}

.meta-item {
  display: flex;
  flex-direction: column;
  gap: 2px;

  &.full-width {
    grid-column: 1 / -1;
  }
}

.meta-label {
  font-size: 11px;
  color: var(--text-tertiary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.meta-value {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.code-value {
  font-family: 'Courier New', monospace;
  color: var(--primary-color);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.link-row {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  min-width: 0;

  .code-value {
    flex: 1;
    min-width: 0;
  }
}

.inline-copy-btn {
  flex-shrink: 0;
  width: 28px;
  height: 28px;
  border: none;
  background: rgba(37, 99, 235, 0.08);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);
  color: var(--primary-color);
  font-size: 14px;

  &:hover {
    background: rgba(37, 99, 235, 0.18);
  }
}

.progress-section {
  .progress-bar {
    height: 6px;
    background: var(--bg-secondary);
    border-radius: var(--radius-full);
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    background: var(--primary-gradient);
    border-radius: var(--radius-full);
    transition: width 0.3s ease;
  }
}

.files-card {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg);
  border: 1px solid var(--border-light);
  overflow: hidden;
}

.card-header {
  padding: var(--space-4);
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

  h2 {
    font-size: 16px;
    font-weight: 600;
    color: var(--text-primary);
  }

  .file-count {
    font-size: 12px;
    color: var(--text-secondary);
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

  svg { width: 18px; height: 18px; color: var(--text-secondary); }
  &:hover { background: var(--primary-color); svg { color: white; } }
  &.is-loading svg { animation: spin 1s linear infinite; }
}

.file-list {
  min-height: 150px;
  max-height: 500px;
  overflow-y: auto;
}

.file-item {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  border-bottom: 1px solid var(--border-light);
  transition: background var(--transition-fast);

  &:last-child { border-bottom: none; }
  &:hover { background: var(--bg-secondary); }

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

  :deep(svg) { width: 20px; height: 20px; color: var(--primary-color); }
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
  }

  .file-meta {
    display: flex;
    align-items: center;
    gap: var(--space-2);
    font-size: 11px;
    color: var(--text-tertiary);
  }

  .meta-divider { color: var(--border-default); }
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

  @media (min-width: 640px) { display: block; }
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

  svg { width: 16px; height: 16px; color: var(--text-tertiary); }
  &:hover { background: rgba(239, 68, 68, 0.1); svg { color: var(--danger-color); } }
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

    svg { width: 28px; height: 28px; color: var(--text-tertiary); }
  }

  h3 { font-size: 15px; font-weight: 600; color: var(--text-primary); margin-bottom: var(--space-2); }
  p { font-size: 13px; color: var(--text-secondary); }
}

.pagination {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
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

  svg { width: 16px; height: 16px; color: var(--text-secondary); }
  &:hover:not(:disabled) { background: var(--primary-color); svg { color: white; } }
  &:disabled { opacity: 0.4; cursor: not-allowed; }
}

.page-info {
  font-size: 13px;
  color: var(--text-secondary);
  .current { font-weight: 600; color: var(--primary-color); }
}

.not-found {
  text-align: center;
  padding: var(--space-12) var(--space-4);

  h2 { font-size: 20px; font-weight: 600; color: var(--text-primary); margin-bottom: var(--space-2); }
  p { font-size: 14px; color: var(--text-secondary); margin-bottom: var(--space-6); }
}

.create-btn {
  display: inline-flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-6);
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  transition: all var(--transition-fast);

  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5); }
}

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
}

.modal-content h3 { font-size: 16px; font-weight: 600; color: var(--text-primary); margin-bottom: var(--space-2); }
.modal-content p { font-size: 13px; color: var(--text-secondary); margin-bottom: var(--space-5); word-break: break-all; }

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

  .btn-cancel { background: var(--bg-secondary); border: 1px solid var(--border-default); color: var(--text-secondary); &:hover { background: var(--bg-primary); } }
  .btn-confirm { background: var(--danger-color); border: none; color: white; &:hover { background: #dc2626; } }
}

@keyframes spin { from { transform: rotate(0deg); } to { transform: rotate(360deg); } }

.modal-enter-active, .modal-leave-active { transition: all var(--transition-base); .modal-content { transition: all var(--transition-base); } }
.modal-enter-from, .modal-leave-to { opacity: 0; .modal-content { transform: scale(0.9); } }
</style>

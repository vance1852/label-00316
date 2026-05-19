<template>
  <div class="task-manage">
    <section class="page-header">
      <h1 class="page-title">
        收集<span class="text-gradient">任务</span>
      </h1>
      <p class="page-subtitle">创建收集任务，生成专属链接，分类收集文件</p>
      <button class="create-btn" @click="showCreateDialog = true">
        <el-icon><Plus /></el-icon>
        <span>创建收集任务</span>
      </button>
    </section>

    <div class="task-grid" v-loading="loading">
      <div
        v-for="task in tasks"
        :key="task.id"
        class="task-card"
        @click="goToDetail(task.id)"
      >
        <div class="card-top">
          <div class="card-title-row">
            <h3 class="card-title">{{ task.title }}</h3>
            <span
              class="status-tag"
              :class="task.is_expired ? 'closed' : 'active'"
            >
              {{ task.is_expired ? '已截止' : '进行中' }}
            </span>
          </div>
          <p v-if="task.description" class="card-desc">{{ task.description }}</p>
        </div>

        <div class="card-meta">
          <div class="meta-item">
            <el-icon><Link /></el-icon>
            <span class="code-text">{{ task.code }}</span>
          </div>
          <div class="meta-item" v-if="task.deadline">
            <el-icon><Clock /></el-icon>
            <span>{{ formatDate(task.deadline) }}</span>
          </div>
        </div>

        <div class="card-progress">
          <div class="progress-info">
            <span>已收集 {{ task.collected_count }}/{{ task.max_file_count }} 个文件</span>
          </div>
          <div class="progress-bar-mini">
            <div
              class="progress-fill-mini"
              :style="{ width: Math.min((task.collected_count / task.max_file_count) * 100, 100) + '%' }"
            ></div>
          </div>
        </div>

        <div class="card-footer">
          <div class="footer-tags">
            <span class="type-tag">{{ formatAllowedTypes(task.allowed_file_types) }}</span>
            <span class="size-tag">{{ task.max_file_size }}MB</span>
          </div>
          <div class="footer-actions" @click.stop>
            <button
              class="action-btn"
              :class="task.status === 'active' ? 'close-btn' : 'reopen-btn'"
              @click.stop="handleToggle(task)"
            >
              {{ task.status === 'active' ? '关闭' : '开启' }}
            </button>
            <button class="action-btn delete-action" @click.stop="handleDelete(task)">
              <el-icon><Delete /></el-icon>
            </button>
          </div>
        </div>
      </div>

      <div v-if="!loading && tasks.length === 0" class="empty-state">
        <div class="empty-icon">
          <el-icon :size="48"><FolderOpened /></el-icon>
        </div>
        <h3>暂无收集任务</h3>
        <p>点击上方按钮创建第一个收集任务</p>
      </div>
    </div>

    <div v-if="total > pageSize" class="pagination">
      <button class="page-btn" :disabled="currentPage === 1" @click="changePage(currentPage - 1)">
        <el-icon><ArrowLeft /></el-icon>
      </button>
      <div class="page-info">
        <span class="current">{{ currentPage }}</span> / <span>{{ totalPages }}</span>
      </div>
      <button class="page-btn" :disabled="currentPage === totalPages" @click="changePage(currentPage + 1)">
        <el-icon><ArrowRight /></el-icon>
      </button>
    </div>

    <Teleport to="body">
      <Transition name="modal">
        <div v-if="showCreateDialog" class="modal-overlay" @click="showCreateDialog = false">
          <div class="modal-content create-modal" @click.stop>
            <div class="modal-header">
              <h3>创建收集任务</h3>
              <button class="close-btn-modal" @click="showCreateDialog = false">
                <el-icon><Close /></el-icon>
              </button>
            </div>

            <div class="modal-body">
              <div class="form-group">
                <label>任务标题 <span class="required">*</span></label>
                <input
                  v-model="form.title"
                  type="text"
                  placeholder="例如：期末作业收集"
                  class="form-input"
                />
              </div>

              <div class="form-group">
                <label>描述说明</label>
                <textarea
                  v-model="form.description"
                  placeholder="上传者将看到此说明..."
                  class="form-textarea"
                  rows="3"
                ></textarea>
              </div>

              <div class="form-row">
                <div class="form-group half">
                  <label>截止时间</label>
                  <input
                    v-model="form.deadline"
                    type="datetime-local"
                    class="form-input"
                  />
                </div>
                <div class="form-group half">
                  <label>最大文件数</label>
                  <input
                    v-model.number="form.max_file_count"
                    type="number"
                    min="1"
                    class="form-input"
                  />
                </div>
              </div>

              <div class="form-group">
                <label>允许的文件类型</label>
                <div class="type-checkboxes">
                  <div
                    v-for="opt in fileTypeOptions"
                    :key="opt.value"
                    class="checkbox-label"
                    :class="{ active: form.allowed_file_types.includes(opt.value) }"
                    @click="toggleFileType(opt.value)"
                  >
                    <span>{{ opt.label }}</span>
                  </div>
                </div>
              </div>

              <div class="form-group">
                <label>单文件大小限制</label>
                <div class="size-radios">
                  <div
                    v-for="opt in sizeOptions"
                    :key="opt.value"
                    class="radio-label"
                    :class="{ active: form.max_file_size === opt.value }"
                    @click="form.max_file_size = opt.value"
                  >
                    <span>{{ opt.label }}</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="modal-actions">
              <button class="btn-cancel" @click="showCreateDialog = false">取消</button>
              <button class="btn-confirm" @click="handleCreate" :disabled="creating">
                {{ creating ? '创建中...' : '创建任务' }}
              </button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>

    <Teleport to="body">
      <Transition name="modal">
        <div v-if="showDeleteModal" class="modal-overlay" @click="showDeleteModal = false">
          <div class="modal-content" @click.stop>
            <div class="modal-icon">!</div>
            <h3>确认删除</h3>
            <p>确定要删除收集任务「{{ taskToDelete?.title }}」吗？已收集的文件不会被删除。</p>
            <div class="modal-actions">
              <button class="btn-cancel" @click="showDeleteModal = false">取消</button>
              <button class="btn-confirm" @click="confirmDelete">删除</button>
            </div>
          </div>
        </div>
      </Transition>
    </Teleport>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Plus, Link, Clock, Delete, Close, ArrowLeft, ArrowRight, FolderOpened } from '@element-plus/icons-vue'
import { getTaskList, createTask, toggleTaskStatus, deleteTask } from '@/api/task'

const router = useRouter()
const tasks = ref([])
const total = ref(0)
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(12)
const totalPages = computed(() => Math.ceil(total.value / pageSize.value))

const showCreateDialog = ref(false)
const creating = ref(false)
const showDeleteModal = ref(false)
const taskToDelete = ref(null)

const fileTypeOptions = [
  { value: 'image', label: '图片' },
  { value: 'document', label: '文档' },
  { value: 'video', label: '视频' },
  { value: 'audio', label: '音频' },
  { value: 'archive', label: '压缩包' },
  { value: 'all', label: '全部' },
]

const sizeOptions = [
  { value: 10, label: '10MB' },
  { value: 50, label: '50MB' },
  { value: 100, label: '100MB' },
]

const form = ref({
  title: '',
  description: '',
  deadline: '',
  allowed_file_types: ['all'],
  max_file_size: 100,
  max_file_count: 100,
})

onMounted(() => { fetchTasks() })

async function fetchTasks() {
  loading.value = true
  try {
    const res = await getTaskList({ page: currentPage.value, page_size: pageSize.value })
    tasks.value = res.data.items
    total.value = res.data.total
  } catch (error) {
    ElMessage.error('获取任务列表失败')
  } finally {
    loading.value = false
  }
}

function changePage(page) {
  currentPage.value = page
  fetchTasks()
}

function goToDetail(id) {
  router.push({ name: 'TaskDetail', params: { id } })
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

function toggleFileType(value) {
  if (value === 'all') {
    form.value.allowed_file_types = ['all']
    return
  }
  const list = form.value.allowed_file_types.filter(t => t !== 'all')
  const idx = list.indexOf(value)
  if (idx >= 0) {
    list.splice(idx, 1)
  } else {
    list.push(value)
  }
  form.value.allowed_file_types = list.length === 0 ? ['all'] : list
}

async function handleToggle(task) {
  try {
    await toggleTaskStatus(task.id)
    ElMessage.success(task.status === 'active' ? '任务已关闭' : '任务已重新开启')
    fetchTasks()
  } catch (error) {
    ElMessage.error(error.message || '操作失败')
  }
}

function handleDelete(task) {
  taskToDelete.value = task
  showDeleteModal.value = true
}

async function confirmDelete() {
  if (!taskToDelete.value) return
  try {
    await deleteTask(taskToDelete.value.id)
    ElMessage.success('删除成功')
    showDeleteModal.value = false
    taskToDelete.value = null
    fetchTasks()
  } catch (error) {
    ElMessage.error(error.message || '删除失败')
  }
}

async function handleCreate() {
  if (!form.value.title.trim()) {
    ElMessage.error('请输入任务标题')
    return
  }
  creating.value = true
  try {
    const payload = { ...form.value }
    if (!payload.deadline) payload.deadline = null
    await createTask(payload)
    ElMessage.success('创建成功')
    showCreateDialog.value = false
    form.value = {
      title: '',
      description: '',
      deadline: '',
      allowed_file_types: ['all'],
      max_file_size: 100,
      max_file_count: 100,
    }
    fetchTasks()
  } catch (error) {
    ElMessage.error(error.message || '创建失败')
  } finally {
    creating.value = false
  }
}
</script>

<style lang="scss" scoped>
.task-manage {
  position: relative;
  z-index: 10;
  flex: 1;
  padding: 0 var(--space-4) var(--space-8);

  @media (min-width: 768px) {
    padding: 0 var(--space-6) var(--space-12);
  }
}

.page-header {
  text-align: center;
  padding: var(--space-8) var(--space-4) var(--space-6);
  position: relative;

  @media (min-width: 768px) {
    padding: var(--space-12) var(--space-6) var(--space-8);
  }
}

.page-title {
  font-size: 28px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: var(--space-3);
  letter-spacing: -0.03em;

  @media (min-width: 768px) {
    font-size: 40px;
  }
}

.page-subtitle {
  font-size: 15px;
  color: var(--text-secondary);
  margin-bottom: var(--space-6);

  @media (min-width: 768px) {
    font-size: 18px;
  }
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
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  transition: all var(--transition-fast);

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5);
  }

  &:active {
    transform: translateY(0);
  }
}

.task-grid {
  max-width: 900px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 1fr;
  gap: var(--space-4);

  @media (min-width: 640px) {
    grid-template-columns: repeat(2, 1fr);
  }
}

.task-card {
  background: var(--bg-card);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  border: 1px solid var(--border-light);
  padding: var(--space-5);
  cursor: pointer;
  transition: all var(--transition-base);
  display: flex;
  flex-direction: column;
  gap: var(--space-3);

  &:hover {
    box-shadow: var(--shadow-lg);
    transform: translateY(-2px);
  }
}

.card-top {
  flex: 1;
}

.card-title-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: var(--space-2);
  margin-bottom: var(--space-2);
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1.4;
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.status-tag {
  padding: 2px 8px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 600;
  flex-shrink: 0;
  white-space: nowrap;

  &.active {
    background: rgba(16, 185, 129, 0.1);
    color: var(--success-color);
  }

  &.closed {
    background: rgba(239, 68, 68, 0.1);
    color: var(--danger-color);
  }
}

.card-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.card-meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-3);
  font-size: 12px;
  color: var(--text-tertiary);
}

.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.code-text {
  font-family: 'Courier New', monospace;
  font-weight: 600;
  color: var(--primary-color);
  letter-spacing: 0.5px;
}

.card-progress {
  .progress-info {
    font-size: 12px;
    color: var(--text-secondary);
    margin-bottom: 4px;
  }
}

.progress-bar-mini {
  height: 4px;
  background: var(--bg-secondary);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.progress-fill-mini {
  height: 100%;
  background: var(--primary-gradient);
  border-radius: var(--radius-full);
  transition: width 0.3s ease;
}

.card-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: var(--space-3);
  border-top: 1px solid var(--border-light);
}

.footer-tags {
  display: flex;
  gap: var(--space-2);
}

.type-tag, .size-tag {
  padding: 2px 8px;
  border-radius: var(--radius-full);
  font-size: 11px;
  font-weight: 500;
}

.type-tag {
  background: rgba(37, 99, 235, 0.1);
  color: var(--primary-color);
}

.size-tag {
  background: var(--bg-secondary);
  color: var(--text-secondary);
}

.footer-actions {
  display: flex;
  gap: var(--space-2);
}

.action-btn {
  padding: 4px 10px;
  border: none;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
  display: flex;
  align-items: center;
  gap: 2px;

  &.close-btn {
    background: rgba(245, 158, 11, 0.1);
    color: var(--warning-color);

    &:hover {
      background: rgba(245, 158, 11, 0.2);
    }
  }

  &.reopen-btn {
    background: rgba(16, 185, 129, 0.1);
    color: var(--success-color);

    &:hover {
      background: rgba(16, 185, 129, 0.2);
    }
  }

  &.delete-action {
    background: transparent;
    color: var(--text-tertiary);
    padding: 4px 6px;

    &:hover {
      background: rgba(239, 68, 68, 0.1);
      color: var(--danger-color);
    }
  }
}

.empty-state {
  grid-column: 1 / -1;
  padding: var(--space-10) var(--space-4);
  text-align: center;

  .empty-icon {
    color: var(--text-tertiary);
    margin-bottom: var(--space-4);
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
  max-width: 900px;
  margin: var(--space-6) auto 0;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: var(--space-3);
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

  &:hover:not(:disabled) {
    background: var(--primary-color);
    color: white;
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
  max-width: 480px;
  width: 100%;
  text-align: center;
  box-shadow: var(--shadow-xl);
  max-height: 90vh;
  overflow-y: auto;

  @media (min-width: 768px) {
    padding: var(--space-8);
  }
}

.create-modal {
  text-align: left;
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: var(--space-5);

  h3 {
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
  }
}

.close-btn-modal {
  width: 32px;
  height: 32px;
  border: none;
  background: var(--bg-secondary);
  border-radius: var(--radius-sm);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all var(--transition-fast);

  &:hover {
    background: rgba(239, 68, 68, 0.1);
    color: var(--danger-color);
  }
}

.modal-body {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);

  label {
    font-size: 13px;
    font-weight: 600;
    color: var(--text-primary);

    .required {
      color: var(--danger-color);
    }
  }

  &.half {
    flex: 1;
  }
}

.form-row {
  display: flex;
  gap: var(--space-3);
}

.form-input, .form-textarea {
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-md);
  font-size: 14px;
  color: var(--text-primary);
  background: var(--bg-primary);
  transition: all var(--transition-fast);

  &:focus {
    outline: none;
    border-color: var(--primary-color);
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.1);
  }

  &::placeholder {
    color: var(--text-tertiary);
  }
}

.form-textarea {
  resize: vertical;
  min-height: 60px;
}

.type-checkboxes, .size-radios {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-2);
}

.checkbox-label, .radio-label {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: var(--space-1) var(--space-3);
  border: 1px solid var(--border-default);
  border-radius: var(--radius-full);
  font-size: 13px;
  cursor: pointer;
  transition: all var(--transition-fast);
  user-select: none;

  &.active {
    background: rgba(37, 99, 235, 0.1);
    border-color: var(--primary-color);
    color: var(--primary-color);
    font-weight: 500;
  }
}

.modal-actions {
  display: flex;
  gap: var(--space-3);
  margin-top: var(--space-5);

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
    background: var(--primary-gradient);
    border: none;
    color: white;
    box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);

    &:hover { box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5); }
    &:disabled { opacity: 0.6; cursor: not-allowed; }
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
}

.modal-content h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.modal-content p {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: var(--space-5);
}

.modal-enter-active, .modal-leave-active {
  transition: all var(--transition-base);
  .modal-content { transition: all var(--transition-base); }
}

.modal-enter-from, .modal-leave-to {
  opacity: 0;
  .modal-content { transform: scale(0.9); }
}
</style>

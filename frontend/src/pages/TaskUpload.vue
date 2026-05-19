<template>
  <div class="task-upload">
    <section v-if="task" class="upload-header">
      <h1 class="upload-title">{{ task.title }}</h1>
      <p v-if="task.description" class="upload-desc">{{ task.description }}</p>
      <div class="upload-limits">
        <span class="limit-tag">
          <el-icon><Document /></el-icon>
          {{ formatAllowedTypes(task.allowed_file_types) }}
        </span>
        <span class="limit-tag">
          <el-icon><Upload /></el-icon>
          单文件不超过 {{ task.max_file_size }}MB
        </span>
        <span class="limit-tag">
          <el-icon><FolderOpened /></el-icon>
          {{ task.collected_count }}/{{ task.max_file_count }} 已收集
        </span>
      </div>
    </section>

    <div v-if="task && task.is_expired" class="ended-notice">
      <div class="ended-icon">
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
          <path d="M12 8V12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <path d="M12 16H12.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </div>
      <h2>该收集已结束</h2>
      <p>此收集任务已截止或已被关闭，不再接受文件上传</p>
    </div>

    <div v-else-if="task && task.is_full" class="ended-notice">
      <div class="ended-icon">
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
          <path d="M12 8V12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <path d="M12 16H12.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </div>
      <h2>该收集已满</h2>
      <p>已达到最大收集文件数，不再接受文件上传</p>
    </div>

    <div v-else-if="task" class="upload-area">
      <div
        class="upload-zone"
        :class="{
          'is-dragover': isDragover,
          'is-uploading': uploading,
          'has-file': selectedFile
        }"
        @dragover.prevent="isDragover = true"
        @dragleave.prevent="isDragover = false"
        @drop.prevent="handleDrop"
        @click="triggerFileInput"
      >
        <input
          ref="fileInput"
          type="file"
          class="file-input"
          @change="handleFileSelect"
          :disabled="uploading"
        />

        <div class="upload-visual">
          <div class="icon-wrapper" :class="{ 'is-uploading': uploading }">
            <div class="icon-bg"></div>
            <svg class="upload-icon" viewBox="0 0 24 24" fill="none">
              <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M17 8L12 3L7 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M12 3V15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <div class="particles">
            <span v-for="i in 6" :key="i" class="particle" :style="{ '--delay': i * 0.2 + 's' }"></span>
          </div>
        </div>

        <div class="upload-text">
          <h3 v-if="!selectedFile">拖放文件到这里</h3>
          <h3 v-else class="file-selected-title">已选择文件</h3>
          <p v-if="!selectedFile">或 <span class="link">点击浏览</span> 选择文件</p>
          <p class="hint">仅支持 {{ formatAllowedTypes(task.allowed_file_types) }}，单文件不超过 {{ task.max_file_size }}MB</p>
        </div>
      </div>

      <Transition name="slide-up">
        <div v-if="selectedFile" class="file-preview">
          <div class="file-info">
            <div class="file-icon-wrapper">
              <component :is="getFileIcon(selectedFile.type)" class="file-type-icon" />
            </div>
            <div class="file-details">
              <span class="file-name">{{ selectedFile.name }}</span>
              <span class="file-meta">
                {{ formatFileSize(selectedFile.size) }} · {{ getFileTypeLabel(selectedFile.type) }}
              </span>
            </div>
            <button v-if="!uploading" class="remove-btn" @click.stop="clearFile">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M18 6L6 18M6 6L18 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div v-if="uploading" class="progress-section">
            <div class="progress-bar">
              <div class="progress-fill" :style="{ width: uploadProgress + '%' }">
                <div class="progress-glow"></div>
              </div>
            </div>
            <div class="progress-info">
              <span class="progress-status">
                {{ uploadProgress < 100 ? '上传中...' : '处理中...' }}
              </span>
              <span class="progress-percent">{{ uploadProgress }}%</span>
            </div>
          </div>

          <button
            v-if="!uploading"
            class="upload-btn"
            @click.stop="startUpload"
          >
            开始上传
          </button>
        </div>
      </Transition>
    </div>

    <div v-else-if="!loading" class="not-found">
      <div class="not-found-icon">
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
          <path d="M12 8V12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          <path d="M12 16H12.01" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </div>
      <h2>收集任务不存在</h2>
      <p>该链接可能已失效或已被删除</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, markRaw } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Document, Picture, VideoPlay, Headset, FolderOpened, Upload } from '@element-plus/icons-vue'
import { getTaskByCode, uploadFileToTask } from '@/api/task'

const route = useRoute()
const task = ref(null)
const loading = ref(true)
const fileInput = ref(null)
const selectedFile = ref(null)
const uploading = ref(false)
const uploadProgress = ref(0)
const isDragover = ref(false)

onMounted(async () => {
  try {
    const code = route.params.code
    const res = await getTaskByCode(code)
    task.value = res.data
  } catch (error) {
    // task not found
  } finally {
    loading.value = false
  }
})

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
  return mimeType.split('/')[1]?.toUpperCase() || '文件'
}

function triggerFileInput() {
  if (!uploading.value) fileInput.value?.click()
}

function handleFileSelect(e) {
  const file = e.target.files?.[0]
  if (file) validateAndSetFile(file)
}

function handleDrop(e) {
  isDragover.value = false
  const file = e.dataTransfer?.files?.[0]
  if (file) validateAndSetFile(file)
}

function validateAndSetFile(file) {
  const maxSize = task.value.max_file_size * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error(`文件大小不能超过 ${task.value.max_file_size}MB`)
    return
  }
  selectedFile.value = file
  uploadProgress.value = 0
}

function clearFile() {
  selectedFile.value = null
  uploadProgress.value = 0
  if (fileInput.value) fileInput.value.value = ''
}

async function startUpload() {
  if (!selectedFile.value || !task.value) return

  uploading.value = true
  uploadProgress.value = 0

  const simulateProgress = () => {
    return new Promise((resolve) => {
      let progress = 0
      const interval = setInterval(() => {
        if (progress < 70) {
          progress += Math.random() * 20 + 10
        } else if (progress < 90) {
          progress += Math.random() * 5 + 2
        }
        if (progress >= 90) {
          progress = 90
          clearInterval(interval)
          resolve()
        }
        uploadProgress.value = Math.min(Math.round(progress), 90)
      }, 60)
    })
  }

  try {
    const [, res] = await Promise.all([
      simulateProgress(),
      uploadFileToTask(selectedFile.value, task.value.code, () => {})
    ])

    uploadProgress.value = 100
    await new Promise(r => setTimeout(r, 300))

    ElMessage({
      message: '上传成功！',
      type: 'success',
      duration: 3000,
      showClose: true,
    })

    clearFile()
    uploading.value = false

    if (task.value) {
      task.value.collected_count += 1
    }

    return
  } catch (error) {
    ElMessage.error(error.message || '上传失败，请重试')
  }

  uploading.value = false
}
</script>

<style lang="scss" scoped>
.task-upload {
  position: relative;
  z-index: 10;
  flex: 1;
  padding: 0 var(--space-4) var(--space-8);

  @media (min-width: 768px) {
    padding: 0 var(--space-6) var(--space-12);
  }
}

.upload-header {
  text-align: center;
  padding: var(--space-8) var(--space-4) var(--space-6);

  @media (min-width: 768px) {
    padding: var(--space-12) var(--space-6) var(--space-8);
  }
}

.upload-title {
  font-size: 28px;
  font-weight: 800;
  color: var(--text-primary);
  margin-bottom: var(--space-3);
  letter-spacing: -0.03em;

  @media (min-width: 768px) {
    font-size: 40px;
  }
}

.upload-desc {
  font-size: 15px;
  color: var(--text-secondary);
  max-width: 500px;
  margin: 0 auto var(--space-4);
  line-height: 1.6;

  @media (min-width: 768px) {
    font-size: 18px;
  }
}

.upload-limits {
  display: flex;
  flex-wrap: wrap;
  justify-content: center;
  gap: var(--space-2);
}

.limit-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  padding: var(--space-1) var(--space-3);
  background: rgba(37, 99, 235, 0.1);
  border-radius: var(--radius-full);
  font-size: 12px;
  font-weight: 500;
  color: var(--primary-color);
}

.upload-area {
  max-width: 600px;
  margin: 0 auto;
}

.upload-zone {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg), var(--shadow-glow);
  border: 1px solid var(--border-light);
  padding: var(--space-8);
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: var(--space-4);
  cursor: pointer;
  transition: all var(--transition-base);
  position: relative;

  @media (min-width: 768px) {
    padding: var(--space-10);
    gap: var(--space-6);
  }

  &::before {
    content: '';
    position: absolute;
    inset: var(--space-3);
    border: 2px dashed var(--border-default);
    border-radius: var(--radius-lg);
    transition: all var(--transition-base);
    pointer-events: none;

    @media (min-width: 768px) {
      inset: var(--space-4);
    }
  }

  &:hover, &.is-dragover {
    &::before {
      border-color: var(--primary-color);
      background: rgba(37, 99, 235, 0.03);
    }
    .icon-wrapper { transform: translateY(-4px); }
    .icon-bg { transform: scale(1.1); }
  }

  &.is-dragover::before {
    border-style: solid;
    background: rgba(37, 99, 235, 0.08);
  }

  &.has-file {
    &::before {
      border-color: var(--success-color);
      border-style: solid;
      background: rgba(16, 185, 129, 0.05);
    }
  }
}

.file-input { display: none; }

.upload-visual {
  position: relative;
  width: 80px;
  height: 80px;
  display: flex;
  align-items: center;
  justify-content: center;

  @media (min-width: 768px) {
    width: 100px;
    height: 100px;
  }
}

.icon-wrapper {
  position: relative;
  z-index: 2;
  width: 60px;
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: transform var(--transition-base);

  @media (min-width: 768px) {
    width: 72px;
    height: 72px;
  }

  &.is-uploading { animation: bounce 1s ease-in-out infinite; }
}

.icon-bg {
  position: absolute;
  inset: 0;
  background: var(--primary-gradient);
  border-radius: var(--radius-lg);
  opacity: 0.1;
  transition: transform var(--transition-base);
}

.upload-icon {
  width: 30px;
  height: 30px;
  color: var(--primary-color);

  @media (min-width: 768px) {
    width: 36px;
    height: 36px;
  }
}

.particles {
  position: absolute;
  inset: 0;
  pointer-events: none;
}

.particle {
  position: absolute;
  width: 6px;
  height: 6px;
  background: var(--primary-color);
  border-radius: 50%;
  opacity: 0;

  .is-dragover &, .is-uploading & {
    animation: particle-float 2s ease-in-out infinite;
    animation-delay: var(--delay);
  }

  &:nth-child(1) { top: 10%; left: 20%; }
  &:nth-child(2) { top: 20%; right: 15%; }
  &:nth-child(3) { bottom: 25%; left: 10%; }
  &:nth-child(4) { bottom: 15%; right: 20%; }
  &:nth-child(5) { top: 50%; left: 5%; }
  &:nth-child(6) { top: 40%; right: 5%; }
}

.upload-text {
  text-align: center;

  h3 {
    font-size: 18px;
    font-weight: 600;
    color: var(--text-primary);
    margin-bottom: var(--space-2);

    @media (min-width: 768px) { font-size: 20px; }
  }

  p {
    font-size: 14px;
    color: var(--text-secondary);
    margin-bottom: var(--space-1);

    @media (min-width: 768px) { font-size: 15px; }
  }

  .link {
    color: var(--primary-color);
    font-weight: 500;
    text-decoration: underline;
    text-underline-offset: 2px;
  }

  .hint {
    font-size: 12px;
    color: var(--text-tertiary);

    @media (min-width: 768px) { font-size: 13px; }
  }
}

.file-preview {
  padding: var(--space-4);
  border-top: 1px solid var(--border-light);
  background: var(--bg-secondary);
  border-radius: 0 0 var(--radius-xl) var(--radius-xl);

  @media (min-width: 768px) {
    padding: var(--space-6);
  }
}

.file-info {
  display: flex;
  align-items: center;
  gap: var(--space-3);

  @media (min-width: 768px) { gap: var(--space-4); }
}

.file-icon-wrapper {
  width: 44px;
  height: 44px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: var(--shadow-sm);
  flex-shrink: 0;

  .file-type-icon { font-size: 22px; color: var(--primary-color); }

  @media (min-width: 768px) {
    width: 48px;
    height: 48px;
    .file-type-icon { font-size: 24px; }
  }
}

.file-details {
  flex: 1;
  min-width: 0;

  .file-name {
    display: block;
    font-size: 14px;
    font-weight: 600;
    color: var(--text-primary);
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;

    @media (min-width: 768px) { font-size: 15px; }
  }

  .file-meta {
    font-size: 12px;
    color: var(--text-secondary);

    @media (min-width: 768px) { font-size: 13px; }
  }
}

.remove-btn {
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

  svg { width: 18px; height: 18px; color: var(--text-tertiary); }
  &:hover { background: rgba(239, 68, 68, 0.1); svg { color: var(--danger-color); } }
}

.progress-section { margin-top: var(--space-4); }

.progress-bar {
  height: 8px;
  background: var(--bg-card);
  border-radius: var(--radius-full);
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--primary-gradient);
  border-radius: var(--radius-full);
  position: relative;
  transition: width 0.3s ease;
}

.progress-glow {
  position: absolute;
  right: 0;
  top: 0;
  bottom: 0;
  width: 40px;
  background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.4));
  animation: shimmer 1.5s infinite;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-top: var(--space-2);
  font-size: 13px;

  .progress-status { color: var(--text-secondary); }
  .progress-percent { font-weight: 600; color: var(--primary-color); }
}

.upload-btn {
  width: 100%;
  margin-top: var(--space-4);
  padding: var(--space-4) var(--space-6);
  background: var(--primary-gradient);
  border: none;
  border-radius: var(--radius-md);
  color: white;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  text-align: center;
  box-shadow: 0 4px 14px 0 rgba(37, 99, 235, 0.4);
  transition: all var(--transition-fast);

  &:hover { transform: translateY(-2px); box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5); }
  &:active { transform: translateY(0); }
}

.ended-notice, .not-found {
  text-align: center;
  padding: var(--space-12) var(--space-4);
  max-width: 500px;
  margin: 0 auto;
}

.ended-icon, .not-found-icon {
  width: 64px;
  height: 64px;
  margin: 0 auto var(--space-4);
  background: var(--bg-secondary);
  border-radius: var(--radius-lg);
  display: flex;
  align-items: center;
  justify-content: center;

  svg { width: 32px; height: 32px; color: var(--text-tertiary); }
}

.ended-notice h2, .not-found h2 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: var(--space-2);
}

.ended-notice p, .not-found p {
  font-size: 14px;
  color: var(--text-secondary);
}

@keyframes bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-8px); }
}

@keyframes particle-float {
  0%, 100% { opacity: 0; transform: translateY(0) scale(0); }
  50% { opacity: 0.6; transform: translateY(-20px) scale(1); }
}

@keyframes shimmer {
  0% { transform: translateX(-100%); }
  100% { transform: translateX(200%); }
}

.slide-up-enter-active, .slide-up-leave-active { transition: all var(--transition-base); }
.slide-up-enter-from, .slide-up-leave-to { opacity: 0; transform: translateY(10px); }
</style>

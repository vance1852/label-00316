<template>
  <div class="upload-card">
    <div v-if="task" class="task-hint">
      <svg viewBox="0 0 24 24" fill="none">
        <path d="M13 16H7V18H13V16ZM17 12H7V14H17V12ZM17 8H7V10H17V8ZM21 19C21 20.1 20.1 21 19 21H5C3.9 21 3 20.1 3 19V5C3 3.9 3.9 3 5 3H9L11 6H19C20.1 6 21 6.9 21 8V19Z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
      </svg>
      <span>{{ limitHint }}</span>
    </div>
    
    <!-- Upload Zone -->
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
      
      <!-- Upload Icon Animation -->
      <div class="upload-visual">
        <div class="icon-wrapper" :class="{ 'is-uploading': uploading }">
          <div class="icon-bg"></div>
          <svg class="upload-icon" viewBox="0 0 24 24" fill="none">
            <path d="M21 15V19C21 19.5304 20.7893 20.0391 20.4142 20.4142C20.0391 20.7893 19.5304 21 19 21H5C4.46957 21 3.96086 20.7893 3.58579 20.4142C3.21071 20.0391 3 19.5304 3 19V15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M17 8L12 3L7 8" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M12 3V15" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        
        <!-- Floating particles -->
        <div class="particles">
          <span v-for="i in 6" :key="i" class="particle" :style="{ '--delay': i * 0.2 + 's' }"></span>
        </div>
      </div>
      
      <!-- Upload Text -->
      <div class="upload-text">
        <h3 v-if="!selectedFile">拖放文件到这里</h3>
        <h3 v-else class="file-selected-title">已选择文件</h3>
        <p v-if="!selectedFile">
          或 <span class="link">点击浏览</span> 选择文件
        </p>
        <p class="hint">{{ generalHint }}</p>
      </div>
    </div>
    
    <!-- Selected File Preview -->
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
        
        <!-- Progress -->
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
        
        <!-- Upload Button -->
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
</template>

<script setup>
import { ref, markRaw, computed } from 'vue'
import { ElMessage } from 'element-plus'
import { Document, Picture, VideoPlay, Headset, FolderOpened } from '@element-plus/icons-vue'
import { uploadFile } from '@/api/file'
import { useFileStore } from '@/stores/file'

const props = defineProps({
  task: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['success'])

const fileStore = useFileStore()

const fileInput = ref(null)
const selectedFile = ref(null)
const uploading = ref(false)
const uploadProgress = ref(0)
const isDragover = ref(false)

const maxSize = computed(() => {
  if (props.task) {
    return props.task.max_file_size
  }
  return 100 * 1024 * 1024
})

const maxSizeMB = computed(() => Math.round(maxSize.value / (1024 * 1024)))

const generalHint = computed(() => {
  if (props.task) {
    return `支持格式：${getTypeLabels(props.task.allowed_file_types_list).join('、')}，单文件不超过 ${maxSizeMB.value}MB`
  }
  return '支持任意格式，最大 100MB'
})

const limitHint = computed(() => {
  if (!props.task) return ''
  
  const hints = []
  const types = getTypeLabels(props.task.allowed_file_types_list)
  hints.push(`仅支持 ${types.join('、')} 格式`)
  hints.push(`单文件不超过 ${maxSizeMB.value}MB`)
  
  if (props.task.max_file_count > 0) {
    hints.push(`还可上传 ${Math.max(0, props.task.max_file_count - props.task.file_count)} 个文件`)
  }
  
  return hints.join(' · ')
})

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

function triggerFileInput() {
  if (!uploading.value) {
    fileInput.value?.click()
  }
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
  if (file.size > maxSize.value) {
    ElMessage.error(`文件大小不能超过 ${maxSizeMB.value}MB`)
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

function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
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

async function startUpload() {
  if (!selectedFile.value) return
  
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
    const taskCode = props.task ? props.task.task_code : null
    const [, res] = await Promise.all([
      simulateProgress(),
      uploadFile(selectedFile.value, () => {}, taskCode)
    ])
    
    uploadProgress.value = 100
    
    await new Promise(r => setTimeout(r, 300))
    
    ElMessage({
      message: '上传成功！',
      type: 'success',
      duration: 3000,
      showClose: true
    })
    
    clearFile()
    uploading.value = false
    
    if (props.task) {
      emit('success', res.data)
    } else {
      setTimeout(() => {
        fileStore.addFile(res.data)
      }, 100)
    }
    
    return
  } catch (error) {
    ElMessage.error(error.message || '上传失败，请重试')
  }
  
  uploading.value = false
}
</script>

<style lang="scss" scoped>
.upload-card {
  background: var(--bg-card);
  border-radius: var(--radius-xl);
  box-shadow: var(--shadow-lg), var(--shadow-glow);
  border: 1px solid var(--border-light);
  overflow: hidden;
}

.task-hint {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3) var(--space-5);
  background: rgba(37, 99, 235, 0.05);
  border-bottom: 1px solid var(--border-light);
  font-size: 13px;
  color: var(--text-secondary);
  
  svg {
    width: 16px;
    height: 16px;
    flex-shrink: 0;
    color: var(--primary-color);
  }
}

.upload-zone {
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
    
    .icon-wrapper {
      transform: translateY(-4px);
    }
    
    .icon-bg {
      transform: scale(1.1);
    }
  }
  
  &.is-dragover {
    &::before {
      border-style: solid;
      background: rgba(37, 99, 235, 0.08);
    }
  }
  
  &.has-file {
    padding: var(--space-8);
    
    &::before {
      border-color: var(--success-color);
      border-style: solid;
      background: rgba(16, 185, 129, 0.05);
    }
  }
}

.file-input {
  display: none;
}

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
  
  &.is-uploading {
    animation: bounce 1s ease-in-out infinite;
  }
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
    
    @media (min-width: 768px) {
      font-size: 20px;
    }
  }
  
  p {
    font-size: 14px;
    color: var(--text-secondary);
    margin-bottom: var(--space-1);
    
    @media (min-width: 768px) {
      font-size: 15px;
    }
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
    
    @media (min-width: 768px) {
      font-size: 13px;
    }
  }
}

// File Preview
.file-preview {
  padding: var(--space-4);
  border-top: 1px solid var(--border-light);
  background: var(--bg-secondary);
  
  @media (min-width: 768px) {
    padding: var(--space-6);
  }
}

.file-info {
  display: flex;
  align-items: center;
  gap: var(--space-3);
  
  @media (min-width: 768px) {
    gap: var(--space-4);
  }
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
  
  .file-type-icon {
    font-size: 22px;
    color: var(--primary-color);
  }
  
  @media (min-width: 768px) {
    width: 48px;
    height: 48px;
    
    .file-type-icon {
      font-size: 24px;
    }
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
  }
  
  .file-meta {
    font-size: 12px;
    color: var(--text-secondary);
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
  
  svg {
    width: 18px;
    height: 18px;
    color: var(--text-tertiary);
  }
  
  &:hover {
    background: rgba(239, 68, 68, 0.1);
    
    svg {
      color: var(--danger-color);
    }
  }
}

// Progress
.progress-section {
  margin-top: var(--space-4);
}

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
  
  .progress-status {
    color: var(--text-secondary);
  }
  
  .progress-percent {
    font-weight: 600;
    color: var(--primary-color);
  }
}

// Upload Button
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
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px 0 rgba(37, 99, 235, 0.5);
  }
  
  &:active {
    transform: translateY(0);
  }
}

// Animations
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

// Transitions
.slide-up-enter-active,
.slide-up-leave-active {
  transition: all var(--transition-base);
}

.slide-up-enter-from,
.slide-up-leave-to {
  opacity: 0;
  transform: translateY(10px);
}
</style>

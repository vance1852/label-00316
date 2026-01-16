<template>
  <div class="upload-card card">
    <div class="card-header">
      <el-icon class="header-icon"><UploadFilled /></el-icon>
      <h2 class="card-title">上传文件</h2>
    </div>
    
    <div class="upload-area">
      <el-upload
        ref="uploadRef"
        class="upload-dragger"
        drag
        :auto-upload="false"
        :show-file-list="false"
        :on-change="handleFileChange"
        :disabled="uploading"
      >
        <div class="upload-content">
          <el-icon class="upload-icon" :class="{ 'is-uploading': uploading }">
            <UploadFilled />
          </el-icon>
          <div class="upload-text">
            <p class="main-text">将文件拖到此处，或<em>点击上传</em></p>
            <p class="sub-text">支持任意类型文件，单个文件不超过 100MB</p>
          </div>
        </div>
      </el-upload>
    </div>
    
    <!-- Selected file info -->
    <div v-if="selectedFile" class="selected-file">
      <div class="file-info">
        <el-icon class="file-icon"><Document /></el-icon>
        <div class="file-details">
          <span class="file-name">{{ selectedFile.name }}</span>
          <span class="file-size">{{ formatFileSize(selectedFile.size) }}</span>
        </div>
        <el-button
          v-if="!uploading"
          type="danger"
          :icon="Delete"
          circle
          size="small"
          @click="clearFile"
        />
      </div>
      
      <!-- Progress bar -->
      <div v-if="uploading" class="progress-wrapper">
        <el-progress
          :percentage="uploadProgress"
          :status="uploadProgress === 100 ? 'success' : ''"
          :stroke-width="10"
        />
        <span class="progress-text">{{ uploadProgress }}%</span>
      </div>
      
      <!-- Upload button -->
      <el-button
        v-if="!uploading"
        type="primary"
        size="large"
        class="upload-btn"
        :icon="Upload"
        @click="startUpload"
      >
        开始上传
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'
import { Upload, UploadFilled, Document, Delete } from '@element-plus/icons-vue'
import { uploadFile } from '@/api/file'
import { useFileStore } from '@/stores/file'

const fileStore = useFileStore()

const uploadRef = ref(null)
const selectedFile = ref(null)
const uploading = ref(false)
const uploadProgress = ref(0)

function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

function handleFileChange(uploadFile) {
  const file = uploadFile.raw
  
  // Validate file size (100MB)
  if (file.size > 100 * 1024 * 1024) {
    ElMessage.error('文件大小不能超过 100MB')
    return
  }
  
  selectedFile.value = file
  uploadProgress.value = 0
}

function clearFile() {
  selectedFile.value = null
  uploadProgress.value = 0
  uploadRef.value?.clearFiles()
}

async function startUpload() {
  if (!selectedFile.value) {
    ElMessage.warning('请先选择文件')
    return
  }
  
  uploading.value = true
  uploadProgress.value = 0
  
  try {
    const res = await uploadFile(selectedFile.value, (progress) => {
      uploadProgress.value = progress
    })
    
    ElMessage.success('上传成功！')
    
    // Add to file list
    fileStore.addFile(res.data)
    
    // Clear selection
    setTimeout(() => {
      clearFile()
    }, 500)
  } catch (error) {
    ElMessage.error(error.message || '上传失败，请重试')
  } finally {
    uploading.value = false
  }
}
</script>

<style lang="scss" scoped>
.upload-card {
  .card-header {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 20px;
    
    .header-icon {
      font-size: 24px;
      color: var(--primary-color);
    }
    
    .card-title {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-primary);
      margin: 0;
    }
  }
  
  .upload-area {
    :deep(.el-upload) {
      width: 100%;
    }
    
    :deep(.el-upload-dragger) {
      width: 100%;
      height: 200px;
      display: flex;
      align-items: center;
      justify-content: center;
      border: 2px dashed var(--border-color);
      border-radius: var(--radius-base);
      background-color: #fafbfc;
      transition: all 0.3s ease;
      
      &:hover {
        border-color: var(--primary-color);
        background-color: #f0f7ff;
      }
    }
  }
  
  .upload-content {
    text-align: center;
    
    .upload-icon {
      font-size: 48px;
      color: var(--primary-color);
      margin-bottom: 16px;
      transition: transform 0.3s ease;
      
      &.is-uploading {
        animation: pulse 1.5s infinite;
      }
    }
    
    .upload-text {
      .main-text {
        font-size: 16px;
        color: var(--text-primary);
        margin-bottom: 8px;
        
        em {
          color: var(--primary-color);
          font-style: normal;
        }
      }
      
      .sub-text {
        font-size: 12px;
        color: var(--text-secondary);
      }
    }
  }
  
  .selected-file {
    margin-top: 20px;
    padding: 16px;
    background-color: #f5f7fa;
    border-radius: var(--radius-base);
    
    .file-info {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .file-icon {
        font-size: 32px;
        color: var(--primary-color);
      }
      
      .file-details {
        flex: 1;
        display: flex;
        flex-direction: column;
        gap: 4px;
        
        .file-name {
          font-size: 14px;
          font-weight: 500;
          color: var(--text-primary);
          word-break: break-all;
        }
        
        .file-size {
          font-size: 12px;
          color: var(--text-secondary);
        }
      }
    }
    
    .progress-wrapper {
      margin-top: 16px;
      display: flex;
      align-items: center;
      gap: 12px;
      
      .el-progress {
        flex: 1;
      }
      
      .progress-text {
        font-size: 14px;
        font-weight: 500;
        color: var(--primary-color);
        min-width: 45px;
        text-align: right;
      }
    }
    
    .upload-btn {
      margin-top: 16px;
      width: 100%;
    }
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    opacity: 1;
  }
  50% {
    transform: scale(1.1);
    opacity: 0.8;
  }
}
</style>

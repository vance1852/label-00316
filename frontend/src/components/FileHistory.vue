<template>
  <div class="history-card card">
    <div class="card-header">
      <div class="header-left">
        <el-icon class="header-icon"><Clock /></el-icon>
        <h2 class="card-title">上传历史</h2>
        <el-tag type="info" size="small">{{ fileStore.total }} 个文件</el-tag>
      </div>
      <el-button
        type="primary"
        :icon="Refresh"
        circle
        size="small"
        :loading="fileStore.loading"
        @click="refreshList"
      />
    </div>
    
    <div class="table-wrapper">
      <el-table
        v-loading="fileStore.loading"
        :data="fileStore.files"
        stripe
        empty-text="暂无上传记录"
      >
        <el-table-column label="文件名" min-width="200">
          <template #default="{ row }">
            <div class="file-name-cell">
              <el-icon class="file-type-icon">
                <component :is="getFileIcon(row.file_type)" />
              </el-icon>
              <span class="file-name" :title="row.original_name">
                {{ row.original_name }}
              </span>
            </div>
          </template>
        </el-table-column>
        
        <el-table-column label="文件大小" width="120" align="center">
          <template #default="{ row }">
            <span class="file-size">{{ formatFileSize(row.file_size) }}</span>
          </template>
        </el-table-column>
        
        <el-table-column label="文件类型" width="150" align="center">
          <template #default="{ row }">
            <el-tag size="small" type="info">
              {{ getFileTypeLabel(row.file_type) }}
            </el-tag>
          </template>
        </el-table-column>
        
        <el-table-column label="上传时间" width="180" align="center">
          <template #default="{ row }">
            <span class="upload-time">{{ formatTime(row.created_at) }}</span>
          </template>
        </el-table-column>
        
        <el-table-column label="操作" width="100" align="center" fixed="right">
          <template #default="{ row }">
            <el-popconfirm
              title="确定要删除这个文件吗？"
              confirm-button-text="确定"
              cancel-button-text="取消"
              @confirm="handleDelete(row.id)"
            >
              <template #reference>
                <el-button
                  type="danger"
                  :icon="Delete"
                  circle
                  size="small"
                />
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- Pagination -->
    <div v-if="fileStore.total > fileStore.pageSize" class="pagination-wrapper">
      <el-pagination
        v-model:current-page="currentPage"
        :page-size="fileStore.pageSize"
        :total="fileStore.total"
        layout="prev, pager, next"
        background
        @current-change="handlePageChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, markRaw } from 'vue'
import { ElMessage } from 'element-plus'
import {
  Clock,
  Refresh,
  Delete,
  Document,
  Picture,
  VideoPlay,
  Headset,
  FolderOpened
} from '@element-plus/icons-vue'
import { useFileStore } from '@/stores/file'

const fileStore = useFileStore()
const currentPage = ref(1)

onMounted(() => {
  fileStore.fetchFiles(1)
})

function formatFileSize(bytes) {
  if (bytes === 0) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i]
}

function formatTime(dateStr) {
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  const hours = String(date.getHours()).padStart(2, '0')
  const minutes = String(date.getMinutes()).padStart(2, '0')
  return `${year}-${month}-${day} ${hours}:${minutes}`
}

function getFileIcon(mimeType) {
  if (!mimeType) return markRaw(Document)
  if (mimeType.startsWith('image/')) return markRaw(Picture)
  if (mimeType.startsWith('video/')) return markRaw(VideoPlay)
  if (mimeType.startsWith('audio/')) return markRaw(Headset)
  if (mimeType.includes('zip') || mimeType.includes('rar') || mimeType.includes('tar')) {
    return markRaw(FolderOpened)
  }
  return markRaw(Document)
}

function getFileTypeLabel(mimeType) {
  if (!mimeType) return '未知'
  if (mimeType.startsWith('image/')) return '图片'
  if (mimeType.startsWith('video/')) return '视频'
  if (mimeType.startsWith('audio/')) return '音频'
  if (mimeType.includes('pdf')) return 'PDF'
  if (mimeType.includes('word') || mimeType.includes('document')) return 'Word'
  if (mimeType.includes('excel') || mimeType.includes('sheet')) return 'Excel'
  if (mimeType.includes('zip') || mimeType.includes('rar')) return '压缩包'
  if (mimeType.includes('text')) return '文本'
  return mimeType.split('/')[1]?.toUpperCase() || '文件'
}

function refreshList() {
  fileStore.fetchFiles(currentPage.value)
}

function handlePageChange(page) {
  fileStore.fetchFiles(page)
}

async function handleDelete(fileId) {
  try {
    await fileStore.deleteFile(fileId)
    ElMessage.success('删除成功')
  } catch (error) {
    ElMessage.error(error.message || '删除失败')
  }
}
</script>

<style lang="scss" scoped>
.history-card {
  .card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 20px;
    
    .header-left {
      display: flex;
      align-items: center;
      gap: 8px;
    }
    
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
  
  .table-wrapper {
    .file-name-cell {
      display: flex;
      align-items: center;
      gap: 8px;
      
      .file-type-icon {
        font-size: 20px;
        color: var(--primary-color);
        flex-shrink: 0;
      }
      
      .file-name {
        overflow: hidden;
        text-overflow: ellipsis;
        white-space: nowrap;
      }
    }
    
    .file-size {
      font-family: 'Monaco', 'Menlo', monospace;
      font-size: 13px;
      color: var(--text-secondary);
    }
    
    .upload-time {
      font-size: 13px;
      color: var(--text-secondary);
    }
  }
  
  .pagination-wrapper {
    margin-top: 20px;
    display: flex;
    justify-content: center;
  }
}
</style>

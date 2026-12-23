<template>
  <div>
    <h3>证书管理</h3>
    <el-upload
      action="/api/v1/student/certificates/upload"
      :headers="uploadHeaders"
      :on-success="handleUploadSuccess"
      :on-error="handleUploadError"
      :before-upload="beforeUpload"
      accept=".jpg,.jpeg,.png,.pdf"
      :limit="1"
    >
      <el-button type="primary">上传证书</el-button>
      <template #tip>
        <div style="color: #999; font-size: 12px;">支持 JPG/JPEG/PNG/PDF 格式，单文件不超过10MB</div>
      </template>
    </el-upload>

    <el-select v-model="filterStatus" placeholder="筛选状态" clearable style="margin: 20px 0;" @change="loadData">
      <el-option label="待识别" value="待识别" />
      <el-option label="识别成功" value="识别成功" />
      <el-option label="识别失败" value="识别失败" />
    </el-select>

    <el-table :data="certificates" border style="width: 100%;">
      <el-table-column prop="cert_name" label="证书名称" />
      <el-table-column prop="issuing_org" label="颁发机构" />
      <el-table-column prop="obtain_date" label="获得日期" />
      <el-table-column prop="ocr_status" label="OCR状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.ocr_status)">{{ row.ocr_status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="duplicate_flag" label="重复标记" width="100" />
      <el-table-column prop="upload_time" label="上传时间" width="180">
        <template #default="{ row }">{{ formatDate(row.upload_time) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="100">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/student/certificates/${row.material_id}`)">详情</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import api from '../../api'
import { ElMessage } from 'element-plus'

const certificates = ref([])
const filterStatus = ref('')

const uploadHeaders = computed(() => ({
  Authorization: `Bearer ${localStorage.getItem('token')}`,
}))

function statusType(status) {
  if (status === '识别成功') return 'success'
  if (status === '识别失败') return 'danger'
  return 'info'
}

function formatDate(d) {
  if (!d) return ''
  return new Date(d).toLocaleString('zh-CN')
}

function beforeUpload(file) {
  const maxSize = 10 * 1024 * 1024
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过10MB')
    return false
  }
  return true
}

function handleUploadSuccess(response) {
  if (response.code === 0) {
    ElMessage.success('上传成功')
    loadData()
  } else {
    ElMessage.error(response.message)
  }
}

function handleUploadError() {
  ElMessage.error('上传失败')
}

async function loadData() {
  try {
    const params = filterStatus.value ? `?ocr_status=${filterStatus.value}` : ''
    certificates.value = await api.get(`/student/certificates${params}`)
  } catch (e) {
    // handled by interceptor
  }
}

onMounted(loadData)
</script>
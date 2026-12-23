<template>
  <div v-if="detail">
    <h3>证书详情</h3>
    <el-descriptions border :column="2">
      <el-descriptions-item label="证书名称">{{ detail.cert_name || '-' }}</el-descriptions-item>
      <el-descriptions-item label="颁发机构">{{ detail.issuing_org || '-' }}</el-descriptions-item>
      <el-descriptions-item label="获得日期">{{ detail.obtain_date || '-' }}</el-descriptions-item>
      <el-descriptions-item label="证书编号">{{ detail.cert_number || '-' }}</el-descriptions-item>
      <el-descriptions-item label="OCR状态">{{ detail.ocr_status }}</el-descriptions-item>
      <el-descriptions-item label="重复标记">{{ detail.duplicate_flag }}</el-descriptions-item>
      <el-descriptions-item label="文件格式">{{ detail.file_format }}</el-descriptions-item>
      <el-descriptions-item label="文件大小">{{ (detail.file_size / 1024).toFixed(1) }} KB</el-descriptions-item>
    </el-descriptions>

    <el-divider content-position="left">置信度</el-divider>
    <div v-if="detail.confidence">
      <el-tag v-for="(val, key) in detail.confidence" :key="key" :type="confType(val)" style="margin: 0 10px;">
        {{ key }}: {{ val }}
      </el-tag>
    </div>

    <el-divider content-position="left">加分核算明细</el-divider>
    <el-table :data="detail.score_items" border>
      <el-table-column prop="rule_name" label="规则名称" />
      <el-table-column prop="category" label="类别" />
      <el-table-column prop="score" label="分值" />
      <el-table-column label="是否封顶">
        <template #default="{ row }">{{ row.capped ? '是' : '否' }}</template>
      </el-table-column>
    </el-table>
    <p style="font-size: 16px; font-weight: bold;">合计加分: {{ detail.total_score }}</p>

    <el-divider content-position="left">核对修改</el-divider>
    <el-form :model="editForm" label-width="100px" style="max-width: 500px;">
      <el-form-item label="证书名称">
        <el-input v-model="editForm.cert_name" />
      </el-form-item>
      <el-form-item label="颁发机构">
        <el-input v-model="editForm.issuing_org" />
      </el-form-item>
      <el-form-item label="获得日期">
        <el-input v-model="editForm.obtain_date" placeholder="YYYY-MM-DD" />
      </el-form-item>
      <el-form-item label="证书编号">
        <el-input v-model="editForm.cert_number" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="saveEdit" :loading="saving">保存修改</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const detail = ref(null)
const editForm = ref({ cert_name: '', issuing_org: '', obtain_date: '', cert_number: '' })
const saving = ref(false)

function confType(val) {
  if (val === '高') return 'success'
  if (val === '中') return 'warning'
  return 'danger'
}

async function loadData() {
  try {
    detail.value = await api.get(`/student/certificates/${route.params.id}`)
    editForm.value = {
      cert_name: detail.value.cert_name || '',
      issuing_org: detail.value.issuing_org || '',
      obtain_date: detail.value.obtain_date || '',
      cert_number: detail.value.cert_number || '',
    }
  } catch (e) {}
}

async function saveEdit() {
  saving.value = true
  try {
    detail.value = await api.put(`/student/certificates/${route.params.id}/ocr-result`, editForm.value)
    ElMessage.success('修改成功，已重新核算加分')
  } catch (e) {} finally {
    saving.value = false
  }
}

onMounted(loadData)
</script>
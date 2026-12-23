<template>
  <div>
    <h3>生成申报表</h3>
    <el-form :model="form" label-width="100px">
      <el-form-item label="学期">
        <el-input v-model="form.semester" placeholder="如 2026-2027-1" />
      </el-form-item>
      <el-form-item label="选择证书">
        <el-select v-model="form.material_ids" multiple placeholder="选择已识别的证书" style="width: 100%;">
          <el-option
            v-for="c in availableCerts"
            :key="c.material_id"
            :label="`${c.cert_name || '未命名'} - ${c.obtain_date || ''}`"
            :value="c.material_id"
            :disabled="c.ocr_status !== '识别成功'"
          />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="generate" :loading="loading">生成预览</el-button>
      </el-form-item>
    </el-form>

    <div v-if="preview">
      <el-divider content-position="left">申报表预览</el-divider>
      <el-descriptions border :column="2">
        <el-descriptions-item label="学号">{{ preview.student_info.student_no }}</el-descriptions-item>
        <el-descriptions-item label="姓名">{{ preview.student_info.name }}</el-descriptions-item>
        <el-descriptions-item label="班级">{{ preview.student_info.class_name }}</el-descriptions-item>
        <el-descriptions-item label="专业">{{ preview.student_info.major }}</el-descriptions-item>
      </el-descriptions>

      <div v-for="item in preview.items" :key="item.material_id" style="margin: 15px 0;">
        <el-card>
          <template #header>{{ item.cert_name }}</template>
          <el-table :data="item.score_items" border size="small">
            <el-table-column prop="rule_name" label="规则名称" />
            <el-table-column prop="category" label="类别" />
            <el-table-column prop="score" label="分值" />
          </el-table>
        </el-card>
      </div>
      <p style="font-size: 18px; font-weight: bold;">合计加分: {{ preview.total_score }}</p>
      <el-button type="success" @click="submit">提交申报</el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const form = ref({ semester: '2026-2027-1', material_ids: [] })
const availableCerts = ref([])
const preview = ref(null)
const loading = ref(false)

async function loadCerts() {
  try {
    availableCerts.value = await api.get('/student/certificates')
  } catch (e) {}
}

async function generate() {
  if (!form.value.material_ids.length) {
    ElMessage.warning('请至少选择一份证书')
    return
  }
  loading.value = true
  try {
    preview.value = await api.post('/student/declarations/generate', form.value)
    ElMessage.success('生成成功')
  } catch (e) {} finally {
    loading.value = false
  }
}

async function submit() {
  try {
    await api.post(`/student/declarations/${preview.value.declaration_id}/submit`)
    ElMessage.success('提交成功')
    router.push('/student/declarations')
  } catch (e) {}
}

onMounted(loadCerts)
</script>
<template>
  <div v-if="detail">
    <h3>审核申报</h3>
    <el-descriptions border :column="2">
      <el-descriptions-item label="学号">{{ detail.student_info?.student_no }}</el-descriptions-item>
      <el-descriptions-item label="姓名">{{ detail.student_info?.name }}</el-descriptions-item>
      <el-descriptions-item label="班级">{{ detail.student_info?.class_name }}</el-descriptions-item>
      <el-descriptions-item label="合计加分">{{ detail.total_score }}</el-descriptions-item>
    </el-descriptions>

    <el-divider content-position="left">证书明细</el-divider>
    <div v-for="item in detail.items" :key="item.material_id" style="margin-bottom: 15px;">
      <el-card>
        <template #header>{{ item.cert_name }}</template>
        <el-table :data="item.score_items" border size="small">
          <el-table-column prop="rule_name" label="规则名称" />
          <el-table-column prop="category" label="类别" />
          <el-table-column prop="score" label="分值" />
        </el-table>
      </el-card>
    </div>

    <el-divider content-position="left">审核操作</el-divider>
    <el-form label-width="100px">
      <el-form-item label="驳回意见">
        <el-input v-model="opinion" type="textarea" :rows="3" placeholder="驳回时必填" />
      </el-form-item>
      <el-form-item>
        <el-button type="success" @click="approve" :loading="loading">审核通过</el-button>
        <el-button type="danger" @click="reject" :loading="loading">驳回</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import api from '../../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const detail = ref(null)
const opinion = ref('')
const loading = ref(false)

async function loadData() {
  try {
    detail.value = await api.get(`/teacher/declarations/${route.params.id}`)
  } catch (e) {}
}

async function approve() {
  loading.value = true
  try {
    await api.post(`/teacher/declarations/${route.params.id}/approve`, { remark: '' })
    ElMessage.success('审核通过')
    router.push('/teacher/pending')
  } catch (e) {} finally {
    loading.value = false
  }
}

async function reject() {
  if (!opinion.value.trim()) {
    ElMessage.warning('请填写驳回意见')
    return
  }
  loading.value = true
  try {
    await api.post(`/teacher/declarations/${route.params.id}/reject`, { opinion: opinion.value })
    ElMessage.success('已驳回')
    router.push('/teacher/pending')
  } catch (e) {} finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>
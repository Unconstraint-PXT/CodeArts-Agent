<template>
  <div v-if="detail">
    <h3>申报详情</h3>
    <el-descriptions border :column="2">
      <el-descriptions-item label="学期">{{ detail.semester }}</el-descriptions-item>
      <el-descriptions-item label="状态">
        <el-tag :type="statusType(detail.status)">{{ detail.status }}</el-tag>
      </el-descriptions-item>
      <el-descriptions-item label="合计加分">{{ detail.total_score }}</el-descriptions-item>
      <el-descriptions-item label="提交时间">{{ formatDate(detail.submit_time) }}</el-descriptions-item>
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

    <div v-if="detail.status === '已驳回' && detail.audit_opinion">
      <el-divider content-position="left">审核意见</el-divider>
      <el-alert type="error" :closable="false">
        <template #title>驳回原因：{{ detail.audit_opinion }}</template>
      </el-alert>
      <p>审核人：{{ detail.audit_teacher }} | 审核时间：{{ formatDate(detail.audit_time) }}</p>
    </div>
    <div v-if="detail.status === '已通过'">
      <el-divider content-position="left">审核信息</el-divider>
      <p>审核人：{{ detail.audit_teacher }} | 审核时间：{{ formatDate(detail.audit_time) }}</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../../api'

const route = useRoute()
const detail = ref(null)

function statusType(status) {
  if (status === '已通过') return 'success'
  if (status === '已驳回') return 'danger'
  if (status === '待审核') return 'warning'
  return 'info'
}

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN')
}

async function loadData() {
  try {
    detail.value = await api.get(`/student/declarations/${route.params.id}`)
  } catch (e) {}
}

onMounted(loadData)
</script>
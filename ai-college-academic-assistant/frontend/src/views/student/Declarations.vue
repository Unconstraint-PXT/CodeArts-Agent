<template>
  <div>
    <h3>我的申报</h3>
    <el-button type="primary" @click="$router.push('/student/declarations/generate')" style="margin-bottom: 15px;">生成新申报表</el-button>
    <el-table :data="declarations" border>
      <el-table-column prop="semester" label="学期" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="total_score" label="合计加分" />
      <el-table-column prop="submit_time" label="提交时间" width="180">
        <template #default="{ row }">{{ formatDate(row.submit_time) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button size="small" @click="$router.push(`/student/declarations/${row.declaration_id}`)">详情</el-button>
          <el-button size="small" type="success" v-if="row.status === '草稿'" @click="submitDecl(row.declaration_id)">提交</el-button>
          <el-button size="small" type="warning" v-if="row.status === '待审核'" @click="withdrawDecl(row.declaration_id)">撤回</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const declarations = ref([])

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
    declarations.value = await api.get('/student/declarations')
  } catch (e) {}
}

async function submitDecl(id) {
  try {
    await ElMessageBox.confirm('确认提交申报？提交后不可直接修改。', '提示')
    await api.post(`/student/declarations/${id}/submit`)
    ElMessage.success('提交成功')
    loadData()
  } catch (e) {}
}

async function withdrawDecl(id) {
  try {
    await ElMessageBox.confirm('确认撤回申报？', '提示')
    await api.post(`/student/declarations/${id}/withdraw`)
    ElMessage.success('撤回成功')
    loadData()
  } catch (e) {}
}

onMounted(loadData)
</script>
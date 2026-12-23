<template>
  <div>
    <h3>待审核申报</h3>
    <el-table :data="declarations" border>
      <el-table-column prop="student_no" label="学号" />
      <el-table-column prop="student_name" label="姓名" />
      <el-table-column prop="class_name" label="班级" />
      <el-table-column prop="semester" label="学期" />
      <el-table-column prop="total_score" label="合计加分" />
      <el-table-column prop="submit_time" label="提交时间" width="180">
        <template #default="{ row }">{{ formatDate(row.submit_time) }}</template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" type="primary" @click="$router.push(`/teacher/audit/${row.declaration_id}`)">审核</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'

const declarations = ref([])

function formatDate(d) {
  if (!d) return '-'
  return new Date(d).toLocaleString('zh-CN')
}

async function loadData() {
  try {
    declarations.value = await api.get('/teacher/declarations/pending')
  } catch (e) {}
}

onMounted(loadData)
</script>
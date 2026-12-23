<template>
  <div>
    <h3>排名计算</h3>
    <el-form :model="form" label-width="100px" inline>
      <el-form-item label="维度">
        <el-select v-model="form.scope" style="width: 120px;">
          <el-option label="班级" value="班级" />
          <el-option label="专业" value="专业" />
          <el-option label="年级" value="年级" />
        </el-select>
      </el-form-item>
      <el-form-item label="范围">
        <el-input v-model="form.scope_value" placeholder="如 计算机1班" style="width: 200px;" />
      </el-form-item>
      <el-form-item label="学期">
        <el-input v-model="form.semester" placeholder="如 2026-2027-1" style="width: 150px;" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="calculate" :loading="loading">计算排名</el-button>
      </el-form-item>
    </el-form>

    <div v-if="result">
      <el-table :data="result.rankings" border>
        <el-table-column prop="rank" label="排名" width="80" />
        <el-table-column prop="student_no" label="学号" />
        <el-table-column prop="student_name" label="姓名" />
        <el-table-column prop="class_name" label="班级" />
        <el-table-column prop="total_score" label="综测总分" />
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import api from '../../api'
import { ElMessage } from 'element-plus'

const form = ref({ scope: '班级', scope_value: '', semester: '2026-2027-1' })
const result = ref(null)
const loading = ref(false)

async function calculate() {
  if (!form.value.scope_value) {
    ElMessage.warning('请输入范围')
    return
  }
  loading.value = true
  try {
    result.value = await api.post('/teacher/ranking/calculate', form.value)
    ElMessage.success('计算完成')
  } catch (e) {} finally {
    loading.value = false
  }
}
</script>
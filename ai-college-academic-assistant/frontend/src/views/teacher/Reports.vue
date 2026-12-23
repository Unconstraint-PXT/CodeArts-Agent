<template>
  <div>
    <h3>报表导出</h3>
    <el-form :model="form" label-width="100px">
      <el-form-item label="维度">
        <el-select v-model="form.scope" style="width: 120px;">
          <el-option label="班级" value="班级" />
          <el-option label="专业" value="专业" />
        </el-select>
      </el-form-item>
      <el-form-item label="范围">
        <el-select v-model="form.scope_values" multiple placeholder="选择范围" style="width: 300px;">
          <el-option label="计算机1班" value="计算机1班" />
          <el-option label="计算机2班" value="计算机2班" />
          <el-option label="软件1班" value="软件1班" />
          <el-option label="计算机科学与技术" value="计算机科学与技术" />
          <el-option label="软件工程" value="软件工程" />
        </el-select>
      </el-form-item>
      <el-form-item label="学期">
        <el-input v-model="form.semester" placeholder="如 2026-2027-1" style="width: 200px;" />
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="exportReport" :loading="loading">导出Excel</el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { ElMessage } from 'element-plus'

const form = ref({ scope: '班级', scope_values: [], semester: '2026-2027-1' })
const loading = ref(false)

async function exportReport() {
  if (!form.value.scope_values.length) {
    ElMessage.warning('请选择范围')
    return
  }
  loading.value = true
  try {
    const token = localStorage.getItem('token')
    const response = await fetch('/api/v1/teacher/reports/export', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(form.value),
    })
    if (!response.ok) throw new Error('导出失败')
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = `综测排名_${form.value.scope_values.join('_')}_${new Date().toISOString().slice(0,10).replace(/-/g,'')}.xlsx`
    a.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
  } catch (e) {
    ElMessage.error('导出失败')
  } finally {
    loading.value = false
  }
}
</script>
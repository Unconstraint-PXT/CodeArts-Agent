<template>
  <div>
    <h3>AI预审</h3>
    <el-form label-width="100px">
      <el-form-item label="选择申报">
        <el-select v-model="selectedIds" multiple placeholder="选择待审核申报（最多50份）" style="width: 100%;">
          <el-option
            v-for="d in declarations"
            :key="d.declaration_id"
            :label="`${d.student_name} - ${d.semester}`"
            :value="d.declaration_id"
          />
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="runPrecheck" :loading="loading">开始预审</el-button>
      </el-form-item>
    </el-form>

    <div v-if="result">
      <el-divider content-position="left">预审结果 (批次: {{ result.batch_id }})</el-divider>
      <div v-for="r in result.results" :key="r.declaration_id" style="margin-bottom: 15px;">
        <el-card>
          <template #header>
            申报: {{ r.declaration_id }}
            <el-tag :type="verdictType(r.verdict)" style="margin-left: 10px;">{{ r.verdict }}</el-tag>
          </template>
          <el-table :data="r.checks" border size="small">
            <el-table-column prop="check_name" label="检查项" />
            <el-table-column label="结果" width="80">
              <template #default="{ row }">
                <el-tag :type="row.passed ? 'success' : 'danger'" size="small">{{ row.passed ? '通过' : '未通过' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="problem" label="问题描述" />
            <el-table-column prop="suggestion" label="建议" />
          </el-table>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'
import { ElMessage } from 'element-plus'

const declarations = ref([])
const selectedIds = ref([])
const result = ref(null)
const loading = ref(false)

function verdictType(v) {
  if (v === '通过') return 'success'
  if (v === '警告') return 'warning'
  return 'danger'
}

async function loadData() {
  try {
    declarations.value = await api.get('/teacher/declarations/pending')
  } catch (e) {}
}

async function runPrecheck() {
  if (!selectedIds.value.length) {
    ElMessage.warning('请选择申报')
    return
  }
  if (selectedIds.value.length > 50) {
    ElMessage.warning('最多选择50份')
    return
  }
  loading.value = true
  try {
    result.value = await api.post('/teacher/precheck', { declaration_ids: selectedIds.value })
    ElMessage.success('预审完成')
  } catch (e) {} finally {
    loading.value = false
  }
}

onMounted(loadData)
</script>
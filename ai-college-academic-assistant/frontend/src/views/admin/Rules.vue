<template>
  <div>
    <h3>加分规则管理</h3>
    <el-button type="primary" @click="openDialog()" style="margin-bottom: 15px;">新增规则</el-button>
    <el-table :data="rules" border>
      <el-table-column prop="rule_name" label="规则名称" />
      <el-table-column prop="match_cert_name" label="匹配关键词" />
      <el-table-column prop="match_org" label="匹配机构" />
      <el-table-column prop="score_value" label="加分分值" />
      <el-table-column prop="category" label="类别" />
      <el-table-column prop="category_cap" label="类别上限" />
      <el-table-column prop="valid_months" label="有效期(月)" />
      <el-table-column prop="status" label="状态" width="80">
        <template #default="{ row }">
          <el-tag :type="row.status === '启用' ? 'success' : 'info'">{{ row.status }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="150">
        <template #default="{ row }">
          <el-button size="small" @click="openDialog(row)">编辑</el-button>
          <el-button size="small" type="danger" @click="deleteRule(row.rule_id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" :title="editingRule ? '编辑规则' : '新增规则'" width="500px">
      <el-form :model="form" label-width="100px">
        <el-form-item label="规则名称"><el-input v-model="form.rule_name" /></el-form-item>
        <el-form-item label="匹配关键词"><el-input v-model="form.match_cert_name" /></el-form-item>
        <el-form-item label="匹配机构"><el-input v-model="form.match_org" placeholder="留空表示不限" /></el-form-item>
        <el-form-item label="加分分值"><el-input-number v-model="form.score_value" :step="0.5" :min="0.5" /></el-form-item>
        <el-form-item label="类别">
          <el-select v-model="form.category">
            <el-option label="学科竞赛" value="学科竞赛" />
            <el-option label="文体活动" value="文体活动" />
            <el-option label="社会实践" value="社会实践" />
            <el-option label="荣誉称号" value="荣誉称号" />
            <el-option label="其他" value="其他" />
          </el-select>
        </el-form-item>
        <el-form-item label="类别上限"><el-input-number v-model="form.category_cap" :step="0.5" :min="0.5" /></el-form-item>
        <el-form-item label="有效期(月)"><el-input-number v-model="form.valid_months" :min="1" /></el-form-item>
        <el-form-item label="状态">
          <el-select v-model="form.status">
            <el-option label="启用" value="启用" />
            <el-option label="禁用" value="禁用" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveRule" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const rules = ref([])
const dialogVisible = ref(false)
const editingRule = ref(null)
const saving = ref(false)
const form = ref({
  rule_name: '', match_cert_name: '', match_org: '', score_value: 1.0,
  category: '学科竞赛', category_cap: 10.0, valid_months: 48, status: '启用',
})

async function loadData() {
  try {
    rules.value = await api.get('/admin/rules')
  } catch (e) {}
}

function openDialog(rule) {
  if (rule) {
    editingRule.value = rule
    form.value = { ...rule, match_org: rule.match_org || '' }
  } else {
    editingRule.value = null
    form.value = { rule_name: '', match_cert_name: '', match_org: '', score_value: 1.0, category: '学科竞赛', category_cap: 10.0, valid_months: 48, status: '启用' }
  }
  dialogVisible.value = true
}

async function saveRule() {
  saving.value = true
  try {
    const data = { ...form.value, match_org: form.value.match_org || null }
    if (editingRule.value) {
      await api.put(`/admin/rules/${editingRule.value.rule_id}`, data)
    } else {
      await api.post('/admin/rules', data)
    }
    ElMessage.success('保存成功')
    dialogVisible.value = false
    loadData()
  } catch (e) {} finally {
    saving.value = false
  }
}

async function deleteRule(id) {
  try {
    await ElMessageBox.confirm('确认删除此规则？', '提示')
    await api.delete(`/admin/rules/${id}`)
    ElMessage.success('删除成功')
    loadData()
  } catch (e) {}
}

onMounted(loadData)
</script>
<template>
  <el-container style="height: 100vh;">
    <el-header style="background: #67c23a; color: white; display: flex; align-items: center; justify-content: space-between;">
      <span style="font-size: 18px;">教师端 - 高校AI学术事务助手</span>
      <span>
        {{ userStore.userInfo?.name }} ({{ userStore.userInfo?.teacher_no }})
        <el-button type="text" style="color: white;" @click="logout">退出</el-button>
      </span>
    </el-header>
    <el-container>
      <el-aside width="200px" style="background: #f5f7fa;">
        <el-menu :default-active="$route.path" router>
          <el-menu-item index="/teacher/pending">待审核申报</el-menu-item>
          <el-menu-item index="/teacher/precheck">AI预审</el-menu-item>
          <el-menu-item index="/teacher/ranking">排名计算</el-menu-item>
          <el-menu-item index="/teacher/reports">报表导出</el-menu-item>
        </el-menu>
      </el-aside>
      <el-main>
        <router-view />
      </el-main>
    </el-container>
  </el-container>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { useUserStore } from '../../stores/user'

const router = useRouter()
const userStore = useUserStore()

function logout() {
  userStore.logout()
  router.push('/login')
}
</script>
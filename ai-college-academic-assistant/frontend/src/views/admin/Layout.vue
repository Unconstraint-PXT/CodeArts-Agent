<template>
  <el-container style="height: 100vh;">
    <el-header style="background: #e6a23c; color: white; display: flex; align-items: center; justify-content: space-between;">
      <span style="font-size: 18px;">管理端 - 高校AI学术事务助手</span>
      <span>
        管理员
        <el-button type="text" style="color: white;" @click="logout">退出</el-button>
      </span>
    </el-header>
    <el-container>
      <el-aside width="200px" style="background: #f5f7fa;">
        <el-menu :default-active="$route.path" router>
          <el-menu-item index="/admin/rules">加分规则管理</el-menu-item>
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
<template>
  <div id="app-container">
    <header class="app-header">
      <el-menu mode="horizontal" :router="true" class="nav-menu">
        <el-menu-item index="/">提交 Review</el-menu-item>
        <el-menu-item index="/history">历史报告</el-menu-item>
      </el-menu>
    </header>
    <main class="app-main">
      <router-view />
    </main>
  </div>
</template>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

#app-container {
  min-height: 100vh;
  background: #f5f7fa;
}

.app-header {
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
}

.nav-menu {
  display: flex;
  justify-content: center;
}

.app-main {
  max-width: 1200px;
  margin: 0 auto;
  padding: 24px;
}
</style>

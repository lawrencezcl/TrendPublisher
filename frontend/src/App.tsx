import React from 'react'
import { Routes, Route } from 'react-router-dom'
import { Layout } from 'antd'

import AppLayout from '@/components/Layout/AppLayout'
import LoginPage from '@/pages/Auth/LoginPage'
import DashboardPage from '@/pages/Dashboard/DashboardPage'
import HotspotsPage from '@/pages/Hotspots/HotspotsPage'
import ContentsPage from '@/pages/Contents/ContentsPage'
import { useAuthStore } from '@/stores/authStore'

const { Content } = Layout

const App: React.FC = () => {
  const { isAuthenticated } = useAuthStore()

  // 如果未登录，显示登录页面
  if (!isAuthenticated) {
    return <LoginPage />
  }

  return (
    <AppLayout>
      <Content style={{ margin: '24px 16px', padding: 24, minHeight: 280 }}>
        <Routes>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/hotspots/*" element={<HotspotsPage />} />
          <Route path="/contents/*" element={<ContentsPage />} />
        </Routes>
      </Content>
    </AppLayout>
  )
}

export default App
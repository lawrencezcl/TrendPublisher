import React from 'react'
import { Row, Col, Card, Statistic, Typography } from 'antd'
import { 
  FireOutlined, 
  FileTextOutlined, 
  SendOutlined, 
  UserOutlined 
} from '@ant-design/icons'

const { Title } = Typography

const DashboardPage: React.FC = () => {
  // 示例统计数据
  const stats = {
    hotspots: 156,
    contents: 89,
    published: 67,
    users: 3,
  }

  return (
    <div>
      <Title level={2}>仪表盘</Title>
      
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="热点数量"
              value={stats.hotspots}
              prefix={<FireOutlined style={{ color: '#ff4d4f' }} />}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="生成内容"
              value={stats.contents}
              prefix={<FileTextOutlined style={{ color: '#1890ff' }} />}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="已发布"
              value={stats.published}
              prefix={<SendOutlined style={{ color: '#52c41a' }} />}
            />
          </Card>
        </Col>
        
        <Col xs={24} sm={12} lg={6}>
          <Card>
            <Statistic
              title="用户数量"
              value={stats.users}
              prefix={<UserOutlined style={{ color: '#722ed1' }} />}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        <Col xs={24} lg={12}>
          <Card title="最新热点">
            <p>暂无数据</p>
          </Card>
        </Col>
        
        <Col xs={24} lg={12}>
          <Card title="最近生成">
            <p>暂无数据</p>
          </Card>
        </Col>
      </Row>
    </div>
  )
}

export default DashboardPage
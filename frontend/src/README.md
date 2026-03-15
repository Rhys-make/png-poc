# 前端项目目录结构

## 📁 目录说明

```
src/
├── components/          # 可复用组件
│   ├── common/         # 通用组件
│   │   ├── Sidebar.vue    # 侧边栏组件
│   │   └── Search.vue     # 搜索组件
│   └── forms/          # 表单组件
│       ├── AddData.vue    # 添加数据表单
│       └── StandardNew.vue # 新建标准表单
├── views/              # 页面级组件
│   ├── auth/           # 认证相关页面
│   │   ├── Login.vue      # 登录页面
│   │   └── Register.vue   # 注册页面
│   └── content/        # 内容相关页面
│       └── ContentList.vue # 内容列表页面
├── stores/             # 状态管理
│   ├── content.js         # 内容状态管理
│   └── user.js           # 用户状态管理
├── config/             # 配置文件
│   └── api.js            # API配置
├── utils/              # 工具函数
│   └── index.js          # 通用工具函数
├── assets/             # 静态资源
│   ├── images/           # 图片资源
│   ├── styles/           # 样式文件
│   └── icons/            # 图标文件
├── router/             # 路由配置
│   └── index.js          # 路由定义
├── App.vue             # 根组件
└── main.js             # 入口文件
```

## 🎯 组件分类原则

### Views (页面组件)
- 对应路由的页面级组件
- 包含完整的页面布局和逻辑
- 通常包含多个子组件

### Components (可复用组件)
- **common/**: 通用组件，可在多个页面中使用
- **forms/**: 表单相关组件，专门处理数据输入

### Stores (状态管理)
- 使用Pinia进行状态管理
- 按功能模块划分store文件

## 📝 开发规范

1. **组件命名**: 使用PascalCase (如: `UserProfile.vue`)
2. **文件命名**: 使用kebab-case (如: `user-profile.vue`)
3. **目录命名**: 使用kebab-case (如: `user-profile/`)
4. **导入路径**: 使用相对路径，避免过深的嵌套

## 🔧 使用示例

```javascript
// 导入页面组件
import Login from '@/views/auth/Login.vue'

// 导入通用组件
import Sidebar from '@/components/common/Sidebar.vue'

// 导入工具函数
import { formatDate, debounce } from '@/utils'

// 导入状态管理
import { useUserStore } from '@/stores/user'
``` 
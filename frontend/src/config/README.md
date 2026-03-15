# API配置说明

## 概述

本项目已将所有的后端API基础地址统一配置在 `api.js` 文件中，方便维护和修改。同时实现了token过期自动处理功能。

## 配置文件

### `api.js`

包含以下配置：

- `API_BASE_URL`: 后端API的基础地址
- `API_ENDPOINTS`: 所有API端点的常量定义
- `TOKEN_EXPIRE_TIME`: Token过期时间（15分钟）
- `saveToken()`: 保存token并记录时间
- `clearToken()`: 清除token和时间记录
- `isTokenExpired()`: 检查token是否过期
- `handleTokenExpired()`: 处理token过期（清除token并跳转登录）
- `startTokenExpirationCheck()`: 启动定期检查token过期
- `buildApiUrl()`: 构建完整API URL的辅助函数
- `getAuthToken()`: 获取认证token的辅助函数
- `authenticatedFetch()`: 创建带认证头的fetch请求

## 使用方法

### 1. 导入配置

```javascript
import { API_BASE_URL, API_ENDPOINTS, authenticatedFetch, saveToken, clearToken } from '../config/api.js'
```

### 2. 使用API端点

```javascript
// 登录请求
const response = await fetch(`${API_BASE_URL}${API_ENDPOINTS.LOGIN}`, {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json'
  },
  body: JSON.stringify({
    username: this.username,
    password: this.password
  })
});

// 使用认证请求
const response = await authenticatedFetch(`${API_BASE_URL}${API_ENDPOINTS.SELECT_DOCUMENTS}`);
```

### 3. Token管理

```javascript
// 保存token（会自动记录保存时间）
saveToken(token);

// 清除token
clearToken();

// 检查token是否过期
if (isTokenExpired()) {
  handleTokenExpired(); // 自动跳转到登录页面
}
```

### 4. 修改API地址

如需修改后端API地址，只需在 `api.js` 文件中修改 `API_BASE_URL` 的值：

```javascript
export const API_BASE_URL = 'http://your-new-api-address:port'
```

## Token过期处理机制

### 自动过期检查
- 应用启动时自动开始检查token过期
- 每分钟检查一次token是否过期
- 15分钟后自动清除token并跳转到登录页面

### 过期触发条件
1. **时间过期**: token保存时间超过15分钟
2. **后端响应**: 后端返回token过期错误（code === 10001）
3. **错误消息**: 后端返回"The token has expired"消息

### 过期处理流程
1. 清除本地存储的token和时间记录
2. 自动跳转到登录页面
3. 显示登录界面供用户重新登录

## 已更新的文件

以下文件已更新为使用统一的API配置和token过期处理：

- `config/api.js` - 新增token过期处理功能
- `main.js` - 启动token过期检查
- `App.vue` - 使用新的token清除函数
- `stores/content.js`
- `test/Login.vue` - 使用新的token保存函数
- `test/Register.vue`
- `test/AddData.vue`
- `test/Search.vue`
- `test/ContentList.vue`
- `test/StandardNew.vue`

## 优势

1. **统一管理**: 所有API地址集中在一个文件中
2. **易于维护**: 修改API地址只需更改一个地方
3. **减少错误**: 避免硬编码地址导致的错误
4. **提高可读性**: 使用常量名称更直观
5. **便于测试**: 可以轻松切换不同环境的API地址
6. **自动过期处理**: token过期后自动跳转登录页面
7. **安全性提升**: 定期检查token有效性，及时清理过期token 
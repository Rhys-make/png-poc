<template>
  <div class="login-split-bg">
    <div class="login-left hero-pane">
      <!-- 中心3D可视化 -->
      <div class="hero-visual">
        <div class="glow" />
        <div class="platform">
          <div class="platform-top" />
          <div class="platform-edge" />
        </div>
        <div class="card3d">
          <!-- 环绕旋转光环 -->
          <div class="orbit"></div>

          <!-- 图书本体 -->
          <div class="card-body">
            <div class="card-shine"></div>
            <div class="card-check" />
            <div class="card-lines">
              <span />
              <span />
              <span />
            </div>
          </div>

          <!-- 顶部书签 -->
          <div class="bookmark"></div>

          <!-- 飘散粒子 -->
          <div class="particles">
            <span style="--d:0s"></span>
            <span style="--d:.6s"></span>
            <span style="--d:1.2s"></span>
            <span style="--d:1.8s"></span>
            <span style="--d:2.4s"></span>
          </div>

          <!-- 背景飘带保留 -->
          <div class="ribbon" />
        </div>
      </div>

      <!-- 底部品牌与标题描述 -->
      <div class="hero-bottom">
        <div
          class="nisit-badge"
          :style="{ backgroundImage: `url(${nisitLogo})` }"
          aria-label="PNG NISIT Logo"
        />
        <div class="hero-copy">
          <h1>AI-Powered Digitalization Platform</h1>
          <p>
            Enhancing efficiency, transparency, and service delivery for the National
            Research Institute in Papua New Guinea.
          </p>
        </div>
      </div>
    </div>
    <div class="login-right">
      <form class="login-form" @submit.prevent="handleLogin">
        <h2 class="login-title">Digital Platform</h2>
        <div class="form-group">
          <label for="username">Username</label>
          <input v-model="username" id="username" type="text" required placeholder="Please enter your username." @blur="checkUsername" />
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <input v-model="password" id="password" type="password" required placeholder="Please enter your password." @blur="checkPassword" />
        </div>
        <button type="submit" :disabled="loading" class="login-btn">
          <span v-if="loading">LOADING...</span>
          <span v-else>LOAD</span>
        </button>
        <router-link class="register-btn" to="/register">
           Register now!
        </router-link>
        <transition name="fade">
          <div v-if="result" :class="['result', resultType]">
            {{ result }}
          </div>
        </transition>
      </form>
      <div class="login-footer">
        <img src="https://dummyimage.com/32x32/42b983/fff&text=T" alt="Brand" />
        <span class="footer-brand">Powered by YourBrand</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
const router = useRouter()

function goToSearch() {
  router.push('/search')
}

// 登录页左下角徽章图（本地公共资源）
// 请将你提供的图片保存为 `frontend/public/nisit.png`
// 运行时通过 /nisit.png 直接访问
const nisitLogo = '/nisit.png'
</script>

<script>
import { setUsername, setUserInfo } from '../../stores/user'
import { API_BASE_URL, API_ENDPOINTS, saveToken } from '../../config/api.js'
export default {
  name: 'Login',
  data() {
    return {
      username: '',
      password: '',
      result: '',
      resultType: '', // success or error
      loading: false
    }
  },
  mounted() {
    // 设置自定义表单验证消息
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    
    if (usernameInput) {
      usernameInput.addEventListener('invalid', function(e) {
        if (usernameInput.validity.valueMissing) {
          usernameInput.setCustomValidity('Please fill in this field.');
        } else {
          usernameInput.setCustomValidity('');
        }
      });
      
      usernameInput.addEventListener('input', function() {
        usernameInput.setCustomValidity('');
      });
    }
    
    if (passwordInput) {
      passwordInput.addEventListener('invalid', function(e) {
        if (passwordInput.validity.valueMissing) {
          passwordInput.setCustomValidity('Please fill in this field.');
        } else {
          passwordInput.setCustomValidity('');
        }
      });
      
      passwordInput.addEventListener('input', function() {
        passwordInput.setCustomValidity('');
      });
    }
  },
  methods: {
    async handleLogin() {
      if (this.loading) return;
      this.result = '';
      this.resultType = '';
      if (!this.username || !this.password) {
        this.result = 'Please fill in the fields.';
        this.resultType = 'error';
        return;
      }
      this.loading = true;
      try {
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
        const data = await response.json();
        
        // 根据后端返回的code处理不同情况
        if (data.code === 200) {
          // 登录成功 - JWT格式
          this.result = data.message || 'Login Successful!';
          this.resultType = 'success';
          
          // 保存JWT token到localStorage
          if (data.token) {
            saveToken(data.token);
          }
          
          // 保存用户信息
          if (data.user) {
            setUserInfo(data.user);
          } else {
            setUsername(this.username);
          }
          
          // 设置登录成功标记，用于显示欢迎弹窗
          localStorage.setItem('showWelcomeModal', 'true');
          
          // 立即路由跳转到主页
          console.log('Login successful, redirecting to /content');
          this.$router.push('/content');
        } else if (data.code === 401) {
          // 认证失败
          this.result = data.message || 'Authentication failed.';
          this.resultType = 'error';
        } else {
          // 其他错误
          this.result = data.message || 'Login failed. Please try again later.';
          this.resultType = 'error';
        }
      } catch (error) {
        console.error('Login request failed:', error);
        this.result = 'Network connection failed. Please check your network connection';
        this.resultType = 'error';
      } finally {
        this.loading = false;
      }
    },
    checkUsername() {
      if (this.username && this.username.length < 3) {
        this.result = 'Username must be at least 3 characters';
        this.resultType = 'error';
      }
    },
    checkPassword() {
      if (this.password && this.password.length < 6) {
        this.result = 'Password must be at least 6 characters';
        this.resultType = 'error';
      }
    }
  }
}
</script>

<style scoped>
.login-split-bg {
  min-height: 100vh;
  display: flex;
  background: #fff;
}
.login-left.hero-pane {
  flex: 0.7;
  background: radial-gradient(60% 80% at 50% 55%, rgba(255, 230, 90, 0.12) 0%, rgba(27, 191, 76, 0.06) 30%, rgba(0,0,0,0) 60%), #0f0e0c;
  color: #fff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 0 40px;
  position: relative;
  overflow: hidden;
}

/* 中心3D视觉区域 */
.hero-visual {
  position: relative;
  width: clamp(260px, 40vw, 560px);
  height: clamp(220px, 32vw, 420px);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 28px;
}
.glow {
  position: absolute;
  width: 120%;
  height: 120%;
  background: radial-gradient(circle at 50% 50%, rgba(248, 255, 164, 0.25) 0%, rgba(27, 191, 76, 0.16) 35%, rgba(255,255,255,0) 60%);
  filter: blur(22px);
  transform: translateY(18px);
}

/* 演示台 */
.platform {
  position: absolute;
  bottom: 18px;
  width: 78%;
  height: 72px;
  background: linear-gradient(180deg, #1a1a1a 0%, #0f0f0f 100%);
  border-radius: 18px;
  box-shadow: 0 12px 40px rgba(0,0,0,0.6), inset 0 0 0 1px rgba(255,255,255,0.05);
}
.platform-top {
  position: absolute;
  top: -6px;
  left: 6%;
  right: 6%;
  height: 10px;
  background: linear-gradient(90deg, rgba(255, 230, 90, 0.6), rgba(43, 205, 94, 0.5));
  border-radius: 10px;
  filter: blur(6px);
}
.platform-edge {
  position: absolute;
  inset: 0;
  border-radius: 18px;
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.06);
}

/* 立体卡片 */
.card3d {
  position: relative;
  transform: translateY(-16px) rotateX(10deg) rotateY(-8deg);
  transform-style: preserve-3d;
  animation: float 4.2s ease-in-out infinite;
}
.orbit {
  position: absolute;
  inset: -30px;
  border-radius: 20px;
  background: conic-gradient(from 0deg, rgba(43,205,94,0.0), rgba(255,230,90,0.15), rgba(43,205,94,0.18), rgba(43,205,94,0.0));
  filter: blur(18px);
  animation: orbit-rotate 8s linear infinite;
}
.card-body {
  width: clamp(160px, 22vw, 260px);
  height: clamp(220px, 30vw, 340px);
  background: linear-gradient(180deg, #2f8e43 0%, #1e6d32 100%);
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(43,205,94,0.25), inset 0 0 0 2px rgba(255,255,255,0.08);
  padding: 18px;
  position: relative;
}
.card-shine {
  position: absolute;
  top: 0;
  left: -30%;
  width: 60%;
  height: 100%;
  background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.18) 50%, rgba(255,255,255,0) 100%);
  transform: skewX(-12deg);
  animation: shine 3.6s ease-in-out infinite;
}
.card-check {
  width: 54px;
  height: 54px;
  border-radius: 50%;
  background: radial-gradient(circle at 50% 50%, #fff 0%, #d6ffd6 70%);
  box-shadow: 0 6px 18px rgba(255,255,255,0.35);
  position: absolute;
  top: 16px;
  left: 16px;
}
.card-lines {
  position: absolute;
  left: 16px;
  right: 16px;
  bottom: 22px;
  display: grid;
  gap: 10px;
}
.card-lines span {
  height: 10px;
  border-radius: 6px;
  background: rgba(255,255,255,0.75);
  box-shadow: 0 2px 8px rgba(0,0,0,0.1);
}
.card-lines span:nth-child(2) { opacity: 0.8; }
.card-lines span:nth-child(3) { opacity: 0.6; }

.bookmark {
  position: absolute;
  top: -8px;
  right: -6px;
  width: 20px;
  height: 40px;
  background: linear-gradient(180deg, #ffe45c 0%, #f6c945 100%);
  clip-path: polygon(0 0, 100% 0, 100% 70%, 50% 100%, 0 70%);
  box-shadow: 0 6px 12px rgba(255,228,92,0.3);
}

.particles {
  position: absolute;
  inset: 0;
  pointer-events: none;
}
.particles span {
  position: absolute;
  left: 50%;
  top: 50%;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: rgba(255,255,255,0.85);
  filter: blur(0.5px);
  animation: fly 2.4s ease-in-out infinite;
  animation-delay: var(--d);
}
.particles span:nth-child(1){ transform: translate(-120%, -80%); }
.particles span:nth-child(2){ transform: translate(140%, -60%); }
.particles span:nth-child(3){ transform: translate(-140%, 60%); }
.particles span:nth-child(4){ transform: translate(120%, 80%); }
.particles span:nth-child(5){ transform: translate(0%, -120%); }

.ribbon {
  position: absolute;
  top: 50%;
  left: 50%;
  width: clamp(140px, 22vw, 260px);
  height: 64px;
  transform: translate(-50%, -50%) rotate(18deg);
  background: linear-gradient(90deg, rgba(43,205,94,0.8), rgba(255,230,90,0.8));
  filter: blur(10px);
  border-radius: 20px;
  opacity: 0.6;
}

@keyframes float {
  0%, 100% { transform: translateY(-16px) rotateX(10deg) rotateY(-8deg); }
  50% { transform: translateY(-6px) rotateX(8deg) rotateY(-6deg); }
}
@keyframes shine {
  0% { left: -40%; opacity: 0; }
  20% { opacity: 1; }
  60% { left: 120%; opacity: 0; }
  100% { left: 120%; opacity: 0; }
}
@keyframes orbit-rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}
@keyframes fly {
  0%, 100% { opacity: 0; transform: translate(0,0) scale(0.8); }
  50% { opacity: 1; transform: translate(10px,-10px) scale(1); }
}

/* 底部品牌与文案 */
.hero-bottom {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-top: 6px;
}
/* Figma片段：79x100，背景图容器写法 */
.nisit-badge {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 0;
  gap: 8.78px;
  width: 79px;
  height: 79px; /* 保证为正方形 */
  aspect-ratio: 1 / 1; /* 进一步保证正方形，在宽度自适应时仍保持比例 */
  background: #ffffff;
  border-radius: 8px;
  /* 背景图片 */
  background-image: var(--nisit-badge-bg);
  background-size: contain; /* 避免裁剪徽标 */
  background-position: center;
  background-repeat: no-repeat;
  /* 兼容绑定方式：直接通过内联 style 传入 backgroundImage */
}
.hero-copy h1 {
  margin: 0 0 6px 0;
  font-size: clamp(18px, 2vw, 28px);
  font-weight: 800;
}
.hero-copy p {
  margin: 0;
  color: #cfcfcf;
  max-width: 520px;
  font-size: clamp(12px, 1.4vw, 16px);
  line-height: 1.5;
}
.login-right {
  flex: 1.3;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #fff;
  position: relative;
}
.login-form {
  width: 100%;
  max-width: 420px;
  background: #fff;
  border-radius: 28px;
  box-shadow: 0 8px 40px 0 rgba(32,81,32,0.13);
  padding: 56px 40px 40px 40px;
  display: flex;
  flex-direction: column;
  align-items: stretch;
  margin: 48px auto;
}

.login-title {
  color: #205120;
  font-size: 2.6rem;
  font-weight: 900;
  margin-bottom: 40px;
  text-align: center;
  letter-spacing: 2px;
  text-shadow: 0 2px 8px rgba(32,81,32,0.08);
}

.form-group {
  margin-bottom: 28px;
  display: flex;
  flex-direction: column;
  align-items: stretch;
}

label {
  margin-bottom: 10px;
  color: #205120;
  font-size: 17px;
  font-weight: 700;
  letter-spacing: 0.5px;
}

input {
  width: 100%;
  max-width: 350px;
  padding: 16px 18px;
  border: 2.5px solid #205120;
  border-radius: 16px;
  font-size: 17px;
  background: #f4f8f6;
  transition: border-color 0.2s, box-shadow 0.2s;
  outline: none;
  box-shadow: 0 1px 4px 0 rgba(32,81,32,0.04);
}

input:focus {
  border-color: #388e3c;
  box-shadow: 0 0 0 3px rgba(56,142,60,0.13);
  background: #fff;
}

.login-btn {
  width: 100%;
  margin-top: 12px;
  padding: 18px;
  background: linear-gradient(90deg, #205120 60%, #388e3c 100%);
  color: #fff;
  border: none;
  border-radius: 16px;
  font-size: 22px;
  font-weight: 900;
  cursor: pointer;
  transition: background 0.2s, box-shadow 0.2s, transform 0.15s;
  box-shadow: 0 4px 16px 0 rgba(32,81,32,0.13);
  letter-spacing: 2.5px;
  text-transform: uppercase;
}

.login-btn:disabled {
  background: #b2dfc7;
  cursor: not-allowed;
  opacity: 0.7;
}

.login-btn:hover:not(:disabled) {
  background: linear-gradient(90deg, #388e3c 60%, #205120 100%);
  box-shadow: 0 8px 24px 0 rgba(56,142,60,0.18);
  transform: translateY(-2px) scale(1.03);
}

.register-btn {
  width: auto;
  min-width: 180px;
  max-width: 320px;
  margin: 22px auto 0 auto;
  padding: 12px 28px;
  background: #fff;
  color: #205120;
  border: 2px solid #205120;
  border-radius: 16px;
  font-size: 18px;
  font-weight: 800;
  cursor: pointer;
  transition: background 0.2s, color 0.2s, box-shadow 0.2s, transform 0.15s;
  box-shadow: 0 2px 8px 0 rgba(32,81,32,0.09);
  text-align: center;
  text-decoration: none;
  letter-spacing: 1px;
  display: block;
}

.register-btn:hover {
  background: #205120;
  color: #fff;
  box-shadow: 0 4px 16px 0 rgba(32,81,32,0.13);
  text-decoration: none;
  transform: translateY(-1px) scale(1.02);
}
.back-btn {
  width: 100%;
  margin-top: 18px;
  padding: 12px;
  background: #fff;
  color: #205120;
  border: 1.5px solid #205120;
  border-radius: 7px;
  font-size: 16px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
}
.back-btn:hover {
  background: #205120;
  color: #fff;
}
.result {
  margin-top: 20px;
  padding: 15px 20px;
  border-radius: 10px;
  font-size: 16px;
  word-break: break-all;
  text-align: center;
  transition: background 0.2s, color 0.2s;
}
.result.success {
  background: #e6f9f0;
  color: #1a7f5a;
  border: 1px solid #b2dfc7;
}
.result.error {
  background: #fff0f0;
  color: #d93025;
  border: 1px solid #f7bdbd;
}
.login-footer {
  margin-top: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  color: #205120;
  font-size: 16px;
  font-weight: 500;
}
.footer-brand {
  color: #388e3c;
  font-weight: 600;
}
@media (max-width: 900px) {
  .login-split-bg {
    flex-direction: column;
  }
  .login-left.hero-pane {
    flex: none;
    min-height: 220px;
    padding: 32px 10px 10px 10px;
  }
  .login-right {
    flex: none;
    min-height: 400px;
    padding: 0 10px;
  }
}
@media (max-width: 500px) {
  .login-form {
    padding: 18px 4px 10px 4px;
    max-width: 98vw;
  }
  .login-title {
    font-size: 20px;
  }
  .login-btn, .register-btn {
    font-size: 15px;
    padding: 10px;
  }
}
</style> 
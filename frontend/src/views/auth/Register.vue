<template>
  <div class="register-split-bg">
    <div class="register-left hero-pane">
      <!-- 中心3D可视化，与登录页一致 -->
      <div class="hero-visual">
        <div class="glow" />
        <div class="platform">
          <div class="platform-top" />
          <div class="platform-edge" />
        </div>
        <div class="card3d">
          <div class="orbit"></div>
          <div class="card-body">
            <div class="card-shine"></div>
            <div class="card-check" />
            <div class="card-lines">
              <span />
              <span />
              <span />
            </div>
          </div>
          <div class="bookmark"></div>
          <div class="particles">
            <span style="--d:0s"></span>
            <span style="--d:.6s"></span>
            <span style="--d:1.2s"></span>
            <span style="--d:1.8s"></span>
            <span style="--d:2.4s"></span>
          </div>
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
    <div class="register-right">
      <form class="register-form" @submit.prevent="handleRegister">
        <h2 class="register-title">Digital Platform</h2>
        <div class="form-group">
          <label for="username">Username</label>
          <input v-model="username" id="username" type="text" required placeholder="Please enter username" />
        </div>
        <div class="form-group">
          <label for="password">Password</label>
          <input v-model="password" id="password" type="password" required placeholder="Please enter password" />
        </div>
        <div class="form-group">
          <label for="confirm_password">Confirm Password</label>
          <input v-model="confirm_password" id="confirm_password" type="password" required placeholder="Please re-enter password" />
        </div>
        <div class="form-group agreement-group">
          <label class="agreement-label" for="agree">
            <input type="checkbox" v-model="agree" id="agree" class="agreement-checkbox" />
            <span class="agreement-text">
              I have read and agree
              <a href="#" class="agreement-link">《User Agreement》</a>
              and
              <a href="#" class="agreement-link">《Privacy Policy》</a>
            </span>
          </label>
        </div>
        <button type="submit" :disabled="loading || !agree" class="register-btn" :class="{ disabled: !agree, 'btn-loading': loading }">
          <span v-if="loading" class="loading-spinner-small"></span>
          <span v-else>Register</span>
        </button>
        <router-link class="back-login-btn" to="/login">Return to Login</router-link>
        <transition name="fade">
          <div v-if="result" :class="['result', resultType]">
            {{ result }}
          </div>
        </transition>
      </form>
      <div class="register-footer">
        <img src="https://dummyimage.com/32x32/42b983/fff&text=T" alt="Brand" />
        <span class="footer-brand">Powered by YourBrand</span>
      </div>
    </div>
  </div>
</template>

<script>
import { API_BASE_URL, API_ENDPOINTS } from '../../config/api.js'
export default {
  name: 'Register',
  data() {
    return {
      username: '',
      password: '',
      confirm_password: '',
      agree: false,
      loading: false,
      result: '',
      resultType: '',
      nisitLogo: '/nisit.png'
    }
  },
  mounted() {
    // 设置自定义表单验证消息
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    const confirmPasswordInput = document.getElementById('confirm_password');
    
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
    
    if (confirmPasswordInput) {
      confirmPasswordInput.addEventListener('invalid', function(e) {
        if (confirmPasswordInput.validity.valueMissing) {
          confirmPasswordInput.setCustomValidity('Please fill in this field.');
        } else {
          confirmPasswordInput.setCustomValidity('');
        }
      });
      
      confirmPasswordInput.addEventListener('input', function() {
        confirmPasswordInput.setCustomValidity('');
      });
    }
  },
  methods: {
    async handleRegister() {
      if (this.loading) return
      this.result = ''
      this.resultType = ''
      if (!this.username || !this.password || !this.confirm_password) {
        this.result = 'Please fill in all fields.'
        this.resultType = 'error'
    return
  }
      if (this.username.length < 3) {
        this.result = 'The username must be at least 3 characters long.'
        this.resultType = 'error'
    return
  }
      if (this.password.length < 6) {
        this.result = 'The password must be at least 6 characters long.'
        this.resultType = 'error'
    return
  }
      if (this.password !== this.confirm_password) {
        this.result = 'The two passwords do not match.'
        this.resultType = 'error'
    return
  }
      if (!this.agree) {
        this.result = 'Please agree to the User Agreement and Privacy Policy first.'
        this.resultType = 'error'
    return
  }
      this.loading = true
  try {
          const response = await fetch(`${API_BASE_URL}${API_ENDPOINTS.REGISTER}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
            username: this.username,
            password: this.password,
            confirm_password: this.confirm_password
      })
    })
    const data = await response.json()
    if (data.code === 200) {
          this.result = 'Registration successful!'
          this.resultType = 'success'
      setTimeout(() => {
        if (typeof window !== 'undefined' && window.$router) {
          window.$router.push('/login')
        } else if (typeof this !== 'undefined' && this.$router) {
          this.$router.push('/login')
        } else {
          location.href = '/login'
        }
      }, 1200)
    } else {
          this.result = data.message || 'Registration failed.'
          this.resultType = 'error'
    }
  } catch (e) {
        this.result = 'Registration failed.：' + e
        this.resultType = 'error'
  } finally {
        this.loading = false
      }
    }
  }
}
</script>

<style scoped>
/* 左侧面板与登录页保持一致 */
.hero-pane {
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
.hero-visual { position: relative; width: clamp(260px, 40vw, 560px); height: clamp(220px, 32vw, 420px); display:flex; align-items:center; justify-content:center; margin-bottom:28px; }
.glow { position:absolute; width:120%; height:120%; background: radial-gradient(circle at 50% 50%, rgba(248,255,164,0.25) 0%, rgba(27,191,76,0.16) 35%, rgba(255,255,255,0) 60%); filter: blur(22px); transform: translateY(18px); }
.platform { position:absolute; bottom:18px; width:78%; height:72px; background: linear-gradient(180deg,#1a1a1a 0%, #0f0f0f 100%); border-radius:18px; box-shadow:0 12px 40px rgba(0,0,0,0.6), inset 0 0 0 1px rgba(255,255,255,0.05); }
.platform-top { position:absolute; top:-6px; left:6%; right:6%; height:10px; background: linear-gradient(90deg, rgba(255,230,90,0.6), rgba(43,205,94,0.5)); border-radius:10px; filter: blur(6px); }
.platform-edge { position:absolute; inset:0; border-radius:18px; box-shadow: inset 0 0 0 1px rgba(255,255,255,0.06); }
.card3d { position:relative; transform: translateY(-16px) rotateX(10deg) rotateY(-8deg); transform-style: preserve-3d; animation: float 4.2s ease-in-out infinite; }
.orbit { position:absolute; inset:-30px; border-radius:20px; background: conic-gradient(from 0deg, rgba(43,205,94,0.0), rgba(255,230,90,0.15), rgba(43,205,94,0.18), rgba(43,205,94,0.0)); filter: blur(18px); animation: orbit-rotate 8s linear infinite; }
.card-body { width: clamp(160px, 22vw, 260px); height: clamp(220px, 30vw, 340px); background: linear-gradient(180deg, #2f8e43 0%, #1e6d32 100%); border-radius: 16px; box-shadow: 0 20px 60px rgba(43,205,94,0.25), inset 0 0 0 2px rgba(255,255,255,0.08); padding: 18px; position: relative; }
.card-shine { position:absolute; top:0; left:-30%; width:60%; height:100%; background: linear-gradient(90deg, rgba(255,255,255,0) 0%, rgba(255,255,255,0.18) 50%, rgba(255,255,255,0) 100%); transform: skewX(-12deg); animation: shine 3.6s ease-in-out infinite; }
.card-check { width:54px; height:54px; border-radius:50%; background: radial-gradient(circle at 50% 50%, #fff 0%, #d6ffd6 70%); box-shadow:0 6px 18px rgba(255,255,255,0.35); position:absolute; top:16px; left:16px; }
.card-lines { position:absolute; left:16px; right:16px; bottom:22px; display:grid; gap:10px; }
.card-lines span { height:10px; border-radius:6px; background: rgba(255,255,255,0.75); box-shadow:0 2px 8px rgba(0,0,0,0.1); }
.card-lines span:nth-child(2){ opacity:.8; } .card-lines span:nth-child(3){ opacity:.6; }
.bookmark { position:absolute; top:-8px; right:-6px; width:20px; height:40px; background: linear-gradient(180deg,#ffe45c 0%, #f6c945 100%); clip-path: polygon(0 0, 100% 0, 100% 70%, 50% 100%, 0 70%); box-shadow: 0 6px 12px rgba(255,228,92,0.3); }
.particles { position:absolute; inset:0; pointer-events:none; }
.particles span { position:absolute; left:50%; top:50%; width:6px; height:6px; border-radius:50%; background: rgba(255,255,255,0.85); filter: blur(.5px); animation: fly 2.4s ease-in-out infinite; animation-delay: var(--d); }
.particles span:nth-child(1){ transform: translate(-120%, -80%); }
.particles span:nth-child(2){ transform: translate(140%, -60%); }
.particles span:nth-child(3){ transform: translate(-140%, 60%); }
.particles span:nth-child(4){ transform: translate(120%, 80%); }
.particles span:nth-child(5){ transform: translate(0%, -120%); }
.ribbon { position:absolute; top:50%; left:50%; width: clamp(140px, 22vw, 260px); height:64px; transform: translate(-50%, -50%) rotate(18deg); background: linear-gradient(90deg, rgba(43,205,94,0.8), rgba(255,230,90,0.8)); filter: blur(10px); border-radius:20px; opacity:.6; }
@keyframes float { 0%,100%{ transform: translateY(-16px) rotateX(10deg) rotateY(-8deg);} 50%{ transform: translateY(-6px) rotateX(8deg) rotateY(-6deg);} }
@keyframes shine { 0%{ left:-40%; opacity:0;} 20%{opacity:1;} 60%{ left:120%; opacity:0;} 100%{ left:120%; opacity:0;} }
@keyframes orbit-rotate { from{ transform: rotate(0deg);} to{ transform: rotate(360deg);} }
@keyframes fly { 0%,100%{ opacity:0; transform: translate(0,0) scale(.8);} 50%{ opacity:1; transform: translate(10px,-10px) scale(1);} }

.hero-bottom { display:flex; align-items:center; gap:16px; margin-top:6px; }
.nisit-badge { display:flex; flex-direction:row; align-items:center; padding:0; gap:8.78px; width:79px; height:79px; aspect-ratio:1/1; background:#fff; border-radius:8px; background-image: var(--nisit-badge-bg); background-size: contain; background-position:center; background-repeat:no-repeat; }
.hero-copy h1 { margin:0 0 6px 0; font-size: clamp(18px,2vw,28px); font-weight:800; }
.hero-copy p { margin:0; color:#cfcfcf; max-width:520px; font-size: clamp(12px,1.4vw,16px); line-height:1.5; }
.register-split-bg {
  min-height: 100vh;
  display: flex;
  background: #fff;
}
.register-left {
  flex: 0.7;
  background: #18150f;
  color: #fff;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 0 40px;
}
.brand-logo img {
  width: 80px;
  height: 80px;
  margin-bottom: 32px;
  border-radius: 16px;
  background: #fff;
}
.brand-title {
  font-size: 2rem;
  font-weight: bold;
  margin-bottom: 18px;
  text-align: left;
}
.brand-desc {
  font-size: 1.1rem;
  color: #e0e0e0;
  max-width: 320px;
  text-align: left;
}
.register-right {
  flex: 1.3;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #fff;
  position: relative;
}
.register-form {
  width: 100%;
  max-width: 400px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 16px 0 rgba(60, 60, 60, 0.08);
  padding: 40px 32px 32px 32px;
  display: flex;
  flex-direction: column;
  align-items: stretch;
}
.register-title {
  color: #205120;
  font-size: 2rem;
  font-weight: bold;
  margin-bottom: 32px;
  text-align: left;
}
.form-group {
  margin-bottom: 22px;
  display: flex;
  flex-direction: column;
  align-items: stretch;
}
label {
  margin-bottom: 7px;
  color: #205120;
  font-size: 15px;
  font-weight: 600;
}
input {
  width: 100%;
  max-width: 350px;
  padding: 12px 14px;
  border: 1.5px solid #205120;
  border-radius: 7px;
  font-size: 15px;
  background: #f5f5f5;
  transition: border-color 0.2s, box-shadow 0.2s;
  outline: none;
}
input:focus {
  border-color: #388e3c;
  box-shadow: 0 0 0 2px rgba(56,142,60,0.12);
  background: #fff;
}
.agreement-group {
  display: flex;
  justify-content: center;
  align-items: center;
  margin: 18px 0 0 0;
}

.agreement-label {
  display: flex;
  align-items: center;
  font-size: 16px;
  color: #205120;
  font-weight: 600;
  cursor: pointer;
  gap: 8px;
}

.agreement-checkbox {
  width: 18px;
  height: 18px;
  accent-color: #205120;
  margin-right: 8px;
}

.agreement-text {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 2px;
  line-height: 1.6;
}

.agreement-link {
  color: #205120;
  text-decoration: underline;
  font-weight: 600;
  margin: 0 2px;
  transition: color 0.2s;
}
.agreement-link:hover {
  color: #388e3c;
}

/* 移动端适配 */
@media (max-width: 600px) {
  .agreement-group {
    justify-content: flex-start;
  }
  .agreement-label {
    font-size: 14px;
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  .agreement-text {
    font-size: 14px;
    flex-wrap: wrap;
  }
}
.agreement-label span {
  display: flex;
  align-items: center;
  gap: 2px;
}
.agreement-label a {
  color: #205120;
  text-decoration: underline;
  margin: 0 2px;
  font-weight: 500;
  transition: color 0.2s;
}
.agreement-label a:hover {
  color: #388e3c;
  text-decoration: underline;
}
.register-btn {
  width: 100%;
  margin-top: 8px;
  padding: 14px;
  background: #205120;
  color: #fff;
  border: none;
  border-radius: 7px;
  font-size: 18px;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.2s, box-shadow 0.2s;
  box-shadow: 0 2px 8px 0 rgba(56,142,60,0.08);
  letter-spacing: 1px;
}
.register-btn:disabled {
  background: #b2dfc7;
  cursor: not-allowed;
}
.register-btn:hover:not(:disabled) {
  background: #388e3c;
  box-shadow: 0 4px 16px 0 rgba(56,142,60,0.13);
}
.register-btn.disabled,
.register-btn:disabled {
  background: #bfe3ce !important;
  color: #fff !important;
  cursor: not-allowed !important;
  border: none !important;
}
.back-login-btn {
  width: auto;
  min-width: 180px;
  max-width: 320px;
  margin: 14px auto 0 auto;
  padding: 10px 24px;
  background: #fff;
  color: #205120;
  border: 1.5px solid #205120;
  border-radius: 7px;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.2s, color 0.2s;
  text-align: center;
  text-decoration: none;
  display: block;
}
.back-login-btn:hover {
  background: #205120;
  color: #fff;
}
.result {
  margin-top: 18px;
  padding: 13px 18px;
  border-radius: 7px;
  font-size: 15px;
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
.register-footer {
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
  .register-split-bg {
    flex-direction: column;
  }
  .register-left {
    flex: none;
    min-height: 220px;
    padding: 32px 10px 10px 10px;
  }
  .register-right {
    flex: none;
    min-height: 400px;
    padding: 0 10px;
  }
}
@media (max-width: 500px) {
  .register-form {
    padding: 18px 4px 10px 4px;
    max-width: 98vw;
  }
  .register-title {
    font-size: 20px;
  }
  .register-btn, .back-login-btn {
    font-size: 15px;
    padding: 10px;
  }
}
</style> 
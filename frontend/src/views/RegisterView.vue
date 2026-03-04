<template>
  <div class="row justify-content-center">
    <div class="col-md-6 col-lg-5">
      <div class="card shadow mt-4">
        <div class="card-body">
          <h3 class="card-title text-center mb-4">Register</h3>
          
          <ul class="nav nav-tabs mb-4" id="registerTabs" role="tablist">
            <li class="nav-item" role="presentation">
              <button class="nav-link active" id="student-tab" data-bs-toggle="tab" data-bs-target="#student-tab-pane" type="button" role="tab" @click="role = 'student'">Student</button>
            </li>
            <li class="nav-item" role="presentation">
              <button class="nav-link" id="company-tab" data-bs-toggle="tab" data-bs-target="#company-tab-pane" type="button" role="tab" @click="role = 'company'">Company</button>
            </li>
          </ul>
          
          <form @submit.prevent="handleRegister">
            <!-- Common Fields -->
            <div class="mb-3">
              <label class="form-label">Username</label>
              <input type="text" v-model="form.username" class="form-control" required />
            </div>
            <div class="mb-3">
              <label class="form-label">Password</label>
              <input type="password" v-model="form.password" class="form-control" required />
            </div>

            <div class="tab-content" id="registerTabContent">
              <!-- Student Fields -->
              <div class="tab-pane fade show active" id="student-tab-pane" role="tabpanel" tabindex="0">
                <div class="mb-3">
                  <label class="form-label">Full Name</label>
                  <input type="text" v-model="form.full_name" class="form-control" :required="role === 'student'" />
                </div>
                <div class="row">
                  <div class="col-md-4 mb-3">
                    <label class="form-label">Branch</label>
                    <input type="text" v-model="form.branch" class="form-control" :required="role === 'student'" />
                  </div>
                  <div class="col-md-4 mb-3">
                    <label class="form-label">CGPA</label>
                    <input type="number" step="0.1" v-model="form.cgpa" class="form-control" :required="role === 'student'" />
                  </div>
                  <div class="col-md-4 mb-3">
                    <label class="form-label">Grad Year</label>
                    <input type="number" v-model="form.graduation_year" class="form-control" :required="role === 'student'" />
                  </div>
                </div>
              </div>

              <!-- Company Fields -->
              <div class="tab-pane fade" id="company-tab-pane" role="tabpanel" tabindex="0">
                <div class="mb-3">
                  <label class="form-label">Company Name</label>
                  <input type="text" v-model="form.company_name" class="form-control" :required="role === 'company'" />
                </div>
                <div class="mb-3">
                  <label class="form-label">HR Contact</label>
                  <input type="text" v-model="form.hr_contact" class="form-control" :required="role === 'company'" />
                </div>
                <div class="mb-3">
                  <label class="form-label">Website</label>
                  <input type="url" v-model="form.website" class="form-control" />
                </div>
              </div>
            </div>

            <div v-if="error" class="alert alert-danger">{{ error }}</div>
            <div v-if="success" class="alert alert-success">{{ success }}</div>

            <button type="submit" class="btn btn-primary w-100" :disabled="loading">
              <span v-if="loading" class="spinner-border spinner-border-sm me-2"></span>
              Register
            </button>
            <div class="mt-3 text-center">
              <p class="mb-0">Already have an account? <router-link to="/login">Login</router-link></p>
            </div>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { apiFetch } from '../utils/api'

const router = useRouter()
const role = ref('student')
const form = ref({  
  username: '', password: '', 
  full_name: '', branch: '', cgpa: null, graduation_year: null,
  company_name: '', hr_contact: '', website: ''
})
const error = ref('')
const success = ref('')
const loading = ref(false)

const handleRegister = async () => {
  error.value = ''
  success.value = ''
  loading.value = true
  
  const endpoint = role.value === 'student' ? '/auth/register/student' : '/auth/register/company'
  const payload = { ...form.value }

  try {
    const res = await apiFetch(endpoint, {
      method: 'POST',
      body: JSON.stringify(payload)
    })
    const data = await res.json()
    if (!res.ok) throw new Error(data.message || 'Registration failed')
    
    success.value = data.message + '. Redirecting to login...'
    setTimeout(() => {
      router.push('/login')
    }, 2000)
  } catch (err) {
    error.value = err.message
  } finally {
    loading.value = false
  }
}
</script>

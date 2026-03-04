<template>
  <div>
    <h2 class="mb-4">Admin Dashboard</h2>
    
    <div class="row mb-4">
      <div class="col-md-4">
        <div class="card text-white bg-primary mb-3">
          <div class="card-body">
            <h5 class="card-title">Total Students</h5>
            <h2 class="card-text">{{ stats.total_students || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-white bg-success mb-3">
          <div class="card-body">
            <h5 class="card-title">Total Companies</h5>
            <h2 class="card-text">{{ stats.total_companies || 0 }}</h2>
          </div>
        </div>
      </div>
      <div class="col-md-4">
        <div class="card text-white bg-warning mb-3">
          <div class="card-body">
            <h5 class="card-title">Total Drives</h5>
            <h2 class="card-text">{{ stats.total_drives || 0 }}</h2>
          </div>
        </div>
      </div>
    </div>

    <!-- Approvals & Management -->
    <ul class="nav nav-tabs" id="adminTabs" role="tablist">
      <li class="nav-item" role="presentation">
        <button class="nav-link active" data-bs-toggle="tab" data-bs-target="#companies" type="button" role="tab">Companies</button>
      </li>
      <li class="nav-item" role="presentation">
        <button class="nav-link" data-bs-toggle="tab" data-bs-target="#drives" type="button" role="tab">Drives</button>
      </li>
      <li class="nav-item" role="presentation">
        <button class="nav-link" data-bs-toggle="tab" data-bs-target="#students" type="button" role="tab">Students</button>
      </li>
    </ul>
    
    <div class="tab-content mt-3" id="adminTabContent">
      <div class="tab-pane fade show active" id="companies" role="tabpanel">
        <table class="table table-bordered table-striped">
          <thead>
            <tr>
              <th>Company Name</th>
              <th>HR Contact</th>
              <th>Website</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in companies" :key="c.id">
              <td>{{ c.company_name }}</td>
              <td>{{ c.hr_contact }}</td>
              <td><a :href="c.website" target="_blank">{{ c.website }}</a></td>
              <td>
                <span :class="{'badge bg-success': c.is_approved, 'badge bg-secondary': !c.is_approved}">
                  {{ c.is_approved ? 'Approved' : 'Pending' }}
                </span>
                <span v-if="c.is_blacklisted" class="badge bg-danger ms-1">Blacklisted</span>
              </td>
              <td>
                <button v-if="!c.is_approved" class="btn btn-sm btn-success me-2" @click="approveCompany(c.id)">Approve</button>
                <button class="btn btn-sm btn-danger" @click="toggleBlacklist(c.user_id)">
                  {{ c.is_blacklisted ? 'Whitelist' : 'Blacklist' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="tab-pane fade" id="drives" role="tabpanel">
        <table class="table table-bordered table-striped">
          <thead>
            <tr>
              <th>ID</th>
              <th>Company Name</th>
              <th>Job Title</th>
              <th>Deadline</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="d in drives" :key="d.id">
              <td>{{ d.id }}</td>
              <td>{{ d.company_name }}</td>
              <td>{{ d.job_title }}</td>
              <td>{{ new Date(d.application_deadline).toLocaleDateString() }}</td>
              <td>
                <span :class="{'badge bg-success': d.status === 'Approved', 'badge bg-warning': d.status === 'Pending', 'badge bg-danger': d.status === 'Closed'}">
                  {{ d.status }}
                </span>
              </td>
              <td>
                <button v-if="d.status === 'Pending'" class="btn btn-sm btn-success" @click="approveDrive(d.id)">Approve</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="tab-pane fade" id="students" role="tabpanel">
        <table class="table table-bordered table-striped">
          <thead>
            <tr>
              <th>Name</th>
              <th>Branch</th>
              <th>CGPA</th>
              <th>Grad Year</th>
              <th>Status</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="s in students" :key="s.id">
              <td>{{ s.full_name }}</td>
              <td>{{ s.branch }}</td>
              <td>{{ s.cgpa }}</td>
              <td>{{ s.graduation_year }}</td>
              <td>
                <span v-if="s.is_blacklisted" class="badge bg-danger">Blacklisted</span>
                <span v-else class="badge bg-success">Active</span>
              </td>
              <td>
                <button class="btn btn-sm btn-danger" @click="toggleBlacklist(s.user_id)">
                  {{ s.is_blacklisted ? 'Whitelist' : 'Blacklist' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { apiFetch } from '../utils/api'

const stats = ref({})
const companies = ref([])
const drives = ref([])
const students = ref([])

const loadData = async () => {
  try {
    const [statsRes, compRes, drivesRes, stuRes] = await Promise.all([
      apiFetch('/admin/dashboard'),
      apiFetch('/admin/companies'),
      apiFetch('/admin/drives'),
      apiFetch('/admin/students')
    ])
    
    stats.value = await statsRes.json()
    companies.value = await compRes.json()
    drives.value = await drivesRes.json()
    students.value = await stuRes.json()
  } catch (error) {
    console.error('Error loading admin data', error)
  }
}

const approveCompany = async (id) => {
  if(confirm('Approve company?')) {
    await apiFetch(`/admin/companies/${id}/approve`, { method: 'POST' })
    loadData()
  }
}

const approveDrive = async (id) => {
  if(confirm('Approve drive?')) {
    await apiFetch(`/admin/drives/${id}/approve`, { method: 'POST' })
    loadData()
  }
}

const toggleBlacklist = async (userId) => {
  if(confirm('Toggle blacklist status for this user?')) {
    await apiFetch(`/admin/users/${userId}/blacklist`, { method: 'POST' })
    loadData()
  }
}

onMounted(() => {
  loadData()
})
</script>

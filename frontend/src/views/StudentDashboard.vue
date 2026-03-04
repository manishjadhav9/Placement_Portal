<template>
  <div>
    <h2 class="mb-4">Student Dashboard</h2>

    <ul class="nav nav-tabs" id="studentTabs" role="tablist">
      <li class="nav-item">
        <button class="nav-link active" data-bs-toggle="tab" data-bs-target="#profile" type="button" role="tab">My Profile</button>
      </li>
      <li class="nav-item">
        <button class="nav-link" data-bs-toggle="tab" data-bs-target="#drives" type="button" role="tab">Placement Drives</button>
      </li>
      <li class="nav-item">
        <button class="nav-link" data-bs-toggle="tab" data-bs-target="#applications" type="button" role="tab">My Applications</button>
      </li>
    </ul>

    <div class="tab-content mt-4">
      <!-- Profile Tab -->
      <div class="tab-pane fade show active" id="profile" role="tabpanel">
        <div class="card p-4 mx-auto" style="max-width: 600px;">
          <form @submit.prevent="updateProfile">
            <div class="mb-3">
              <label>Full Name</label>
              <input type="text" class="form-control" v-model="profileForm.full_name" required>
            </div>
            <div class="mb-3">
              <label>Branch</label>
              <input type="text" class="form-control" v-model="profileForm.branch" required>
            </div>
            <div class="mb-3">
              <label>CGPA</label>
              <input type="number" step="0.1" class="form-control" v-model="profileForm.cgpa" required>
            </div>
            <div class="mb-3">
              <label>Graduation Year</label>
              <input type="number" class="form-control" v-model="profileForm.graduation_year" required>
            </div>
            <button type="submit" class="btn btn-primary w-100">Save Changes</button>
          </form>
        </div>
      </div>

      <!-- Drives Tab -->
      <div class="tab-pane fade" id="drives" role="tabpanel">
        <div class="row">
          <div class="col-md-6 mb-3" v-for="d in drives" :key="d.id">
            <div class="card h-100 shadow-sm">
              <div class="card-body d-flex flex-column">
                <h5 class="card-title">{{ d.job_title }}</h5>
                <h6 class="card-subtitle mb-2 text-muted">{{ d.company_name }}</h6>
                <p class="card-text mb-1" style="flex-grow: 1;">{{ d.job_description }}</p>
                <p class="small text-muted mb-1">
                  <strong>Eligibility:</strong> {{ d.eligibility_branch }} | Min CGPA: {{ d.eligibility_cgpa }}
                </p>
                <p class="small text-danger mb-3"><strong>Deadline:</strong> {{ new Date(d.application_deadline).toLocaleDateString() }}</p>
                <button class="btn btn-outline-primary mt-auto" @click="apply(d.id)">Apply Now</button>
              </div>
            </div>
          </div>
          <div v-if="drives.length === 0" class="col-12 text-center text-muted">
            <p>No placement drives available right now.</p>
          </div>
        </div>
      </div>

      <!-- Applications Tab -->
      <div class="tab-pane fade" id="applications" role="tabpanel">
        <div class="d-flex justify-content-between mb-3 align-items-center">
          <h4 class="mb-0">My Applications History</h4>
          <button class="btn btn-outline-success btn-sm" @click="exportCSV">Export as CSV</button>
        </div>
        <div class="table-responsive">
          <table class="table table-striped table-hover align-middle">
            <thead class="table-dark">
              <tr>
                <th>Company</th>
                <th>Job Title</th>
                <th>Applied On</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="app in applications" :key="app.id">
                <td>{{ app.company_name }}</td>
                <td>{{ app.job_title }}</td>
                <td>{{ new Date(app.applied_on).toLocaleDateString() }}</td>
                <td>
                  <span class="badge" 
                        :class="{'bg-primary': app.status==='Applied', 'bg-warning': app.status==='Shortlisted', 'bg-success': app.status==='Selected', 'bg-danger': app.status==='Rejected'}">
                    {{ app.status }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
          <div v-if="applications.length === 0" class="text-center text-muted mt-3">
            <p>You have not applied to any drives yet.</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { apiFetch } from '../utils/api'

const profile = ref(null)
const profileForm = ref({ full_name: '', branch: '', cgpa: 0, graduation_year: '' })
const drives = ref([])
const applications = ref([])

const loadStudentData = async () => {
  try {
    const profRes = await apiFetch('/student/profile')
    profile.value = await profRes.json()
    profileForm.value = { ...profile.value }

    const drivesRes = await apiFetch('/student/drives')
    drives.value = await drivesRes.json()

    const appsRes = await apiFetch('/student/applications')
    applications.value = await appsRes.json()
  } catch(e) { console.error('Error fetching student data', e) }
}

const updateProfile = async () => {
  try {
    await apiFetch('/student/profile', { method: 'PUT', body: JSON.stringify(profileForm.value) })
    alert('Profile Updated Successfully')
    loadStudentData()
  } catch(e) { alert(e.message) }
}

const apply = async (driveId) => {
  if(!confirm('Are you sure you want to apply to this drive?')) return;
  try {
    const res = await apiFetch(`/student/drives/${driveId}/apply`, { method: 'POST' })
    const data = await res.json()
    if(!res.ok) throw new Error(data.message)
    alert('Applied successfully!')
    loadStudentData() // Refresh applications
  } catch (err) {
    alert(err.message)
  }
}

const exportCSV = async () => {
  try {
    const res = await apiFetch(`/student/export`, { method: 'POST' })
    const data = await res.json()
    if(!res.ok) throw new Error(data.message)
    alert(data.message) // Alerting user that the generic async batch job has been submitted
  } catch (err) {
    alert('Export Failed: ' + err.message)
  }
}

onMounted(() => loadStudentData())
</script>

<template>
  <div>
    <h2 class="mb-4">Company Dashboard</h2>
    
    <div v-if="!profile?.is_approved" class="alert alert-warning">
      Your company profile is currently pending approval by the Admin. You cannot create placement drives until approved.
    </div>

    <!-- Company Tabs -->
    <ul class="nav nav-tabs" id="companyTabs" role="tablist">
      <li class="nav-item">
        <button class="nav-link active" data-bs-toggle="tab" data-bs-target="#profile" type="button" role="tab">Profile</button>
      </li>
      <li class="nav-item">
        <button class="nav-link" data-bs-toggle="tab" data-bs-target="#drives" type="button" role="tab">My Drives</button>
      </li>
    </ul>

    <div class="tab-content mt-3">
      <!-- Profile Tab -->
      <div class="tab-pane fade show active" id="profile" role="tabpanel">
        <div class="card p-4">
          <form @submit.prevent="updateProfile">
            <div class="mb-3">
              <label>Company Name</label>
              <input type="text" class="form-control" v-model="profileForm.company_name" required>
            </div>
            <div class="mb-3">
              <label>HR Contact</label>
              <input type="text" class="form-control" v-model="profileForm.hr_contact" required>
            </div>
            <div class="mb-3">
              <label>Website</label>
              <input type="url" class="form-control" v-model="profileForm.website">
            </div>
            <button type="submit" class="btn btn-primary">Update Profile</button>
          </form>
        </div>
      </div>

      <!-- Drives Tab -->
      <div class="tab-pane fade" id="drives" role="tabpanel">
        <div class="d-flex justify-content-between mb-3" v-if="profile?.is_approved">
          <h4>Established Drives</h4>
          <button class="btn btn-success" data-bs-toggle="modal" data-bs-target="#createDriveModal">Create Drive</button>
        </div>

        <table class="table table-bordered">
          <thead>
            <tr>
              <th>Job Title</th>
              <th>Status</th>
              <th>Deadline</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="d in drives" :key="d.id">
              <td>{{ d.job_title }}</td>
              <td><span class="badge bg-secondary">{{ d.status }}</span></td>
              <td>{{ new Date(d.application_deadline).toLocaleDateString() }}</td>
              <td>
                <button class="btn btn-sm btn-info" @click="viewApplications(d.id)" data-bs-toggle="modal" data-bs-target="#applicationsModal">View Applicants</button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Create Drive Modal -->
    <div class="modal fade" id="createDriveModal" tabindex="-1">
      <div class="modal-dialog">
        <div class="modal-content">
          <form @submit.prevent="createDrive">
            <div class="modal-header">
              <h5 class="modal-title">Create Placement Drive</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
            </div>
            <div class="modal-body">
              <div class="mb-3">
                <label>Job Title</label>
                <input type="text" class="form-control" v-model="newDrive.job_title" required>
              </div>
              <div class="mb-3">
                <label>Description</label>
                <textarea class="form-control" v-model="newDrive.job_description" required></textarea>
              </div>
              <div class="mb-3">
                <label>Eligibility Branch (e.g. CSE,ECE)</label>
                <input type="text" class="form-control" v-model="newDrive.eligibility_branch" required>
              </div>
              <div class="mb-3">
                <label>Minimum CGPA</label>
                <input type="number" step="0.1" class="form-control" v-model="newDrive.eligibility_cgpa" required>
              </div>
              <div class="mb-3">
                <label>Application Deadline</label>
                <input type="datetime-local" class="form-control" v-model="newDrive.application_deadline" required>
              </div>
            </div>
            <div class="modal-footer">
              <button type="submit" class="btn btn-primary" data-bs-dismiss="modal">Create</button>
            </div>
          </form>
        </div>
      </div>
    </div>

    <!-- Applications Modal -->
    <div class="modal fade" id="applicationsModal" tabindex="-1">
      <div class="modal-dialog modal-xl">
        <div class="modal-content">
          <div class="modal-header">
            <h5 class="modal-title">Student Applications</h5>
            <button type="button" class="btn-close" data-bs-dismiss="modal"></button>
          </div>
          <div class="modal-body">
            <table class="table">
              <thead>
                <tr>
                  <th>Student Name</th>
                  <th>Branch</th>
                  <th>CGPA</th>
                  <th>Applied On</th>
                  <th>Status</th>
                  <th>Action</th>
                </tr>
              </thead>
              <tbody>
                <tr v-for="app in applications" :key="app.id">
                  <td>{{ app.student_name }}</td>
                  <td>{{ app.branch }}</td>
                  <td>{{ app.cgpa }}</td>
                  <td>{{ new Date(app.applied_on).toLocaleDateString() }}</td>
                  <td><strong>{{ app.status }}</strong></td>
                  <td>
                    <select class="form-select form-select-sm" @change="updateStatus(app.id, $event.target.value)">
                      <option value="" disabled selected>Update Status</option>
                      <option value="Shortlisted">Shortlist</option>
                      <option value="Selected">Select</option>
                      <option value="Rejected">Reject</option>
                    </select>
                  </td>
                </tr>
              </tbody>
            </table>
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
const profileForm = ref({ company_name: '', hr_contact: '', website: '' })
const drives = ref([])
const newDrive = ref({ job_title: '', job_description: '', eligibility_branch: '', eligibility_cgpa: 0, application_deadline: '' })
const applications = ref([])

const loadCompanyData = async () => {
  try {
    const profRes = await apiFetch('/company/profile')
    const profData = await profRes.json()
    profile.value = profData
    profileForm.value = { ...profData }
    
    if(profData.is_approved) {
      const driveRes = await apiFetch('/company/drives')
      drives.value = await driveRes.json()
    }
  } catch(e) { console.error('Error fetching company data', e) }
}

const updateProfile = async () => {
  await apiFetch('/company/profile', { method: 'PUT', body: JSON.stringify(profileForm.value) })
  alert('Profile Updated!')
  loadCompanyData()
}

const createDrive = async () => {
  const payload = {
    ...newDrive.value,
    application_deadline: newDrive.value.application_deadline + ':00Z'
  }
  await apiFetch('/company/drives', { method: 'POST', body: JSON.stringify(payload) })
  newDrive.value = { job_title: '', job_description: '', eligibility_branch: '', eligibility_cgpa: 0, application_deadline: '' }
  loadCompanyData()
}

const viewApplications = async (driveId) => {
  applications.value = []
  const res = await apiFetch(`/company/drives/${driveId}/applications`)
  applications.value = await res.json()
}

const updateStatus = async (appId, status) => {
  await apiFetch(`/company/applications/${appId}/status`, {
    method: 'PUT',
    body: JSON.stringify({ status })
  })
  // Ideally refresh applications silently by updating the object
  const index = applications.value.findIndex(a => a.id === appId)
  if(index !== -1) applications.value[index].status = status
}

onMounted(() => loadCompanyData())
</script>

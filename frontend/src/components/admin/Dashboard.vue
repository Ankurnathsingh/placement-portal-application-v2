<template>
    <div>
        <h3>Admin Dashboard</h3>
     
        <div class="row text-center mt-4">
            <div class="col-md-3">
                <div class="card shadow p-3">
                    <h6>Total Students</h6>
                    <h3>{{dashboard.total_students}}</h3>
                    <RouterLink to="/admin/students" class="btn btn-outline-primary btn-sm"> View All </RouterLink>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow p-3">
                    <h6>Total Companies</h6>
                    <h3>{{dashboard.total_companies}}</h3>
                    <RouterLink class="btn btn-outline-primary btn-sm" to="/admin/companies"> View All </RouterLink>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow p-3">
                    <h6>Total Drives</h6>
                    <h3>{{dashboard.total_drives}}</h3>
                    <RouterLink class="btn btn-outline-primary btn-sm" to="/admin/drives"> View All </RouterLink>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow p-3">
                    <h6>Total Applications</h6>
                    <h3>{{dashboard.total_applications}}</h3>
                    <RouterLink class="btn btn-outline-primary btn-sm" to="/admin/applications"> View All </RouterLink>
                </div>
            </div>
        </div>
    </div>
</template>


<script>

import{ getAdminDashboard } from "../../services/admin"

export default{
    data(){
        return{
            dashboard:{}
            }
        },

async mounted(){
    const response = await getAdminDashboard()
    this.dashboard=response.data
    }
}

</script>
<template>

    <div>

        <h3>Company Dashboard</h3>

        <div class="row text-center mt-4">
            <div class="col-md-3">
                <div class="card shadow p-3">

                    <h6>Total Students</h6>
                    <h3>{{ dashboard.total_students }}</h3>

                    <RouterLink to="/company/applications" class="btn btn-sm btn-outline-primary"> View All </RouterLink>

                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow p-3">

                    <h6>Total Placement Drives</h6>
                    <h3>{{ dashboard.total_drives }}</h3>

                    <RouterLink to="/company/drives" class="btn btn-sm btn-outline-primary"> View All </RouterLink>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow p-3">

                    <h6>Total Applications</h6>
                    <h3>{{ dashboard.total_applications }}</h3>

                    <RouterLink to="/company/applications" class="btn btn-sm btn-outline-primary"> View All </RouterLink>
                </div>
            </div>

            <div class="col-md-3">
                <div class="card shadow p-3">

                    <h6>Shortlisted Candidates</h6>
                    <h3>{{ dashboard.total_shortlisted }}</h3>

                    <RouterLink to="/company/applications" class="btn btn-sm btn-outline-primary"> View All </RouterLink>
                </div>
            </div>
        </div>
    </div>
</template>


<script setup>

import { ref, onMounted } from "vue";
import { getCompanyDashboard } from "../../services/company";

const dashboard = ref({

    total_students: 0,
    total_drives: 0,
    total_applications: 0,
    total_shortlisted: 0

});

const loadDashboard = async () => {
    try {
        const response = await getCompanyDashboard();
        dashboard.value = response.data;
    }

    catch (error) {
        console.log(error);
    }
};

onMounted(loadDashboard);

</script>
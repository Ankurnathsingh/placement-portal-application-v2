<template>
    <div>
        <h3>Placement Drive Details</h3>

        <div class="card shadow mt-3" style="max-width: 600px;">
            <div class="card-header bg-primary text-white">
                <h5 class="mb-0">{{ drive.title }}</h5>
            </div>

            <div class="card-body">
                <p><strong>Job Description:</strong> {{ drive.job_description }}</p>
                <p><strong>Required Skills:</strong> {{ drive.required_skills }}</p>
                <p><strong>Required Experience:</strong> {{ drive.required_experience }}</p>
                <p><strong>Location:</strong> {{ drive.job_location }}</p>
                <p><strong>Salary Package:</strong> {{ drive.salary_package }}</p>
                <p><strong>Job Type:</strong> {{ drive.job_type }}</p>
                <p><strong>Minimum CGPA:</strong> {{ drive.min_cgpa }}</p>
                <p><strong>Benefits:</strong> {{ drive.benefits || "Not specified" }}</p>
                <p><strong>Application Deadline:</strong> {{ formatDate(drive.deadline) }}</p>

                <p>
                    <strong>Status:</strong>
                    <span class="badge ms-2" :class="statusBadge(drive.status)">{{ formatStatus(drive.status) }}</span>
                </p>

                <p><strong>Total Applications:</strong> {{ drive.total_applications }}</p>

                <RouterLink :to="`/company/drives/${drive.id}/applications`" class="btn btn-primary">View Applicants</RouterLink>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { useRoute } from "vue-router";
import { getCompanyDrive } from "../../services/company";

const route = useRoute();
const drive = ref({});

const loadDrive = async () => {
    try {
        const response = await getCompanyDrive(route.params.id);
        drive.value = response.data.drive;
    }
    catch (error) {
        console.log(error);
    }
};

const statusBadge = (status) => {
    if (status === "approved") {
        return "bg-success";
    }

    if (status === "rejected") {
        return "bg-danger";
    }

    if (status === "Pending") {
        return "bg-warning text-dark";
    }

    if (status === "blocked") {
        return "bg-dark";
    }

    return "bg-secondary";
};

const formatStatus = (status) => {
    if (!status) {
        return "";
    }

    return status.charAt(0).toUpperCase() + status.slice(1);
};

const formatDate = (date) => {
    if (!date) {
        return "";
    }

    return new Date(date).toLocaleDateString();
};

onMounted(loadDrive);
</script>
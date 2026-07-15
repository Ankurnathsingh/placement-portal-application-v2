<template>
    <div>
        <div class="d-flex justify-content-between">
            <h3>Placement Drives</h3>
            <RouterLink to="/company/drives/create" class="btn btn-primary">+ Create New Drive</RouterLink>
        </div>

        <div class="card shadow mt-3">
            <div class="card-header">
                <div class="row fw-bold">
                    <div class="col-2">Title</div>
                    <div class="col-2">Applications Received</div>
                    <div class="col-2">Deadline</div>
                    <div class="col-2">Status</div>
                    <div class="col-4">Action</div>
                </div>
            </div>

            <div class="card-body">
                <div v-for="drive in drives" :key="drive.id" class="row py-2 border-bottom align-items-center" :class="statusClass(drive.status)">
                    <div class="col-2">{{ drive.title }}</div>
                    <div class="col-2">{{ drive.total_applications }}</div>
                    <div class="col-2">{{ formatDate(drive.deadline) }}</div>
                    <div class="col-2">{{ formatStatus(drive.status) }}</div>

                    <div class="col-4 d-flex gap-1 flex-wrap">
                        <RouterLink :to="`/company/drives/${drive.id}`" class="btn btn-sm btn-info">View</RouterLink>
                        <RouterLink :to="`/company/drives/${drive.id}/applications`" class="btn btn-sm btn-primary">Applicants</RouterLink>
                        <RouterLink v-if="drive.status !== 'blocked'" :to="`/company/drives/${drive.id}/edit`" class="btn btn-sm btn-info">Edit</RouterLink>

                        <button v-if="drive.status !== 'blocked' && drive.status !== 'closed'" class="btn btn-sm btn-danger" @click="closeDrive(drive.id)">Close</button>
                        <button v-if="drive.status === 'closed'" class="btn btn-sm btn-success" @click="openDrive(drive.id)">Open</button>
                    </div>
                </div>

                <p v-if="drives.length === 0" class="text-center text-muted my-3">No placement drives created.</p>
            </div>
        </div>
    </div>
</template>

<script setup>
import { ref, onMounted } from "vue";
import { getCompanyDrives, closeCompanyDrive, openCompanyDrive } from "../../services/company";

const drives = ref([]);

const loadDrives = async () => {
    try {
        const response = await getCompanyDrives();
        drives.value = response.data.drives;
    }
    catch (error) {
        console.log(error);
    }
};

const closeDrive = async (id) => {
    try {
        await closeCompanyDrive(id);
        await loadDrives();
    }
    catch (error) {
        alert(error.response?.data?.message || "Unable to close drive");
    }
};

const openDrive = async (id) => {
    try {
        await openCompanyDrive(id);
        await loadDrives();
    }
    catch (error) {
        alert(error.response?.data?.message || "Unable to reopen drive");
    }
};

const statusClass = (status) => {
    if (status === "approved") {
        return "status-approved";
    }

    if (status === "rejected") {
        return "status-rejected";
    }

    if (status === "Pending") {
        return "status-pending";
    }

    return "status-blacklisted";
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

onMounted(loadDrives);
</script>

<style scoped>
.status-approved { background-color: #e6f9ed; }
.status-rejected { background-color: #fdeaea; }
.status-blacklisted { background-color: #f2f2f2; }
.status-pending { background-color: #ffffff; }
</style>